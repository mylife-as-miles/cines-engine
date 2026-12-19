/* C18 · SKILLS, AGENTS AND REVIEWS ("The handbook has changed twenty times" to "what's still short.")
   The handbook's real history (the 20 commits that touched .claude/skills/cines-engine, 19 Nov to 1 Dec, on every branch) scrolls
   while the book thickens: the count lands on 20 by "times" and the first commit lights on "born". The agents and reviewers are
   Claude, so they are drawn only as small Claude Code windows (MK.agent, MK.reviewer: never faces or kit figures). A team of six
   windows (Seven Days of No's agents, each with its role) pops in on "team", each gets its own folder and files on "owning its
   own files"; the orchestrator (a larger Claude Code window) docks at the top, sends messages to them, saves the two real
   snapshot commits and, on "runs the reviews", two violet reviewer windows pop out of it. A fresh reviewer: a big new window
   slides in with its history blank beside the team's full ones, a "?" inside it on "never seen". It sees a contact sheet of
   Seven Days of No with the sound off, scores the fixed rubric (that film's first round: the real scores) and fills five slots
   for fixes. The lower score counts: two reviewer windows side by side, each with a level (no numbers: the rule, not a recorded
   pair; no real pair of two reviewers' scores exists in the repo), the pass mark on both on "The", a red ring round the lower
   on "lower", and on "counts" the higher dims while the lower is carried down to the bar. Seven Days of No's three rounds
   (7.2, 7.0, 7.4) under the 7.5 bar; its thumbnail goes up on the shelf beside the gaps said plainly, and the director's chair
   takes the sign-off. A notebook of short notes (marks, no words), then the screenplay with a line struck out. Copy this: two
   flat rounds, stop, a note to the chair; the Copy card on "tell". Round 3: only the first shot comes in by the orange wipe. */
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
  T.lowerW = W('lower', { after: T.lower });
  const C = MKD.C, INK = C.INK, line = MKD.line, GREY = '#6A7180';
  const BG = '#BFD9D6';
  const hero = (c, o) => c.fig('hero', Object.assign({ s: 0.62, face: 1, pose: 'stand', expr: 'neutral', dy: -FILM.breath(c.t, 3) }, o));
  const [REV1, REV2] = MK.REVIEWERS;   // keys only: they seed each reviewer window's rows (never passed to c.fig)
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
  // the team: Seven Days of No's agents (its README: each owns its files): characters, sets, engine, sound, packaging, thumbnails
  const TEAM = MK.agentFaces.map(a => [a.who, a.role]);
  const FILES = ['kit/pov.js', 'kit/sets.js', 'film/', 'audio/', 'publish/', 'thumbs/'];
  const GRID = [[300, 560], [870, 560], [1440, 560], [300, 830], [870, 830], [1440, 830]], AR = 78, OW = { x: 120, y: 80, w: 1080, h: 340 };
  // the six windows, popping in on "team" (each typing its own rows), each with its folder and files on "owning its own files"
  function team(c, dim) {
    const g = c.g, t = c.t;
    TEAM.forEach(([who, role], i) => {
      const [x, y] = GRID[i], tin = T.team - 0.2 + i * 0.1; if (t < tin) return;
      const k = seg(t, tin, tin + 0.35, 'outBack');
      g.save(); g.globalAlpha *= clamp(k * 2, 0, 1) * (1 - 0.45 * (dim || 0)); g.translate(x, y); g.scale(0.6 + 0.4 * k, 0.6 + 0.4 * k); g.translate(-x, -y);
      MK.agent(g, who, x, y, AR, role, { px: 48, work: seg(t, tin + 0.2, tin + 1.4) });
      g.restore();
      const fk = seg(t, T.owning + i * 0.1, T.owning + 0.35 + i * 0.1, 'outCubic'); if (fk <= 0) return;
      g.save(); g.globalAlpha *= clamp(fk * 2, 0, 1) * (1 - 0.45 * (dim || 0)); g.translate((1 - fk) * -30, 0);
      const fx = x + AR * 1.1 + 52, fy = y - 8; MKD.rr(g, fx - 34, fy - 24, 68, 52, 6); MKD.fs(g, '#F6D58E', 3.4); MKD.rr(g, fx - 34, fy - 34, 30, 14, 4); MKD.fs(g, '#F6D58E', 3);
      MKD.text(g, FILES[i], fx + 50, fy + 2, { px: 48, weight: 800 });
      g.restore();
    });
  }

  FILM.seq({
    id: 'C18', title: 'Skills, agents and reviews', chapter: 'Skills, agents and reviews', from: T.a, bg: BG,
    sound(S) {
      S.cue('page_flip', T.born, { x: 1500 });
      S.cue('send', T.passes + 0.2, { x: 960 });
      S.cue('camera_shutter', T.saves + 0.15, { x: 960 });
      S.cue('pop', T.runs + 0.15, { x: 1500 });
      S.cue('whoosh', T.reviewers + 0.05, { x: 1500 });
      S.cue('click', T.lowerW + 0.05, { x: 1360 });
      S.cue('wrong', T.failed + 0.3, { x: 960 });
      S.cue('stamp_yes', T.signed + 0.1, { x: 1500 });
      S.cue('whoosh_2', T.tell + 0.1, { x: 1300 });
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
          STAGE.chapterCard(c, T.a + 0.05, T.a + 1.8, 'Skills, agents and reviews');
        } },
      // ---------------------------------------------------------------- the team and the orchestrator (one shot)
      { at: T.team - 0.2, name: 'a team of six Claude Code windows, each with its role, its folder and files; the orchestrator window docks at the top, sends messages, saves the two snapshots, and two reviewer windows pop out of it', in: 'cut', push: { from: 1.0, to: 1.02, x: 960, y: 600 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, '#F6D7B0');
          team(c);
          // the orchestrator: a larger Claude Code window slides in at the top on "One orchestrator"
          MKD.slideIn(g, t, T.orch, -80, 0, () => MKD.term(g, OW.x, OW.y, OW.w, OW.h, { t, title: 'Claude Code · orchestrator', px: 36, rows: [
            { who: 'claude', text: 'messages to the six agents', at: T.passes, lit: t > T.passes && t < T.saves },
            { text: '9d9d2ea9 Seven days of no: work in progress', at: T.saves + 0.1, color: C.GOLD, lit: t > T.saves + 0.1 && t < T.runs },
            { text: '233c8497 Firstborn: work in progress', at: T.saves + 0.55, color: C.GOLD, lit: t > T.saves + 0.55 && t < T.runs },
            { who: 'claude', text: 'reviews: two fresh reviewers', at: T.runs + 0.05, lit: t > T.runs + 0.05 } ] }), 0.35);
          // messages: envelopes between the orchestrator and the agents
          if (t > T.passes - 0.1 && t < T.saves + 0.4) for (let i = 0; i < 6; i++) {
            const lt = t - T.passes + i * 0.27; if (lt < 0) continue; const u = (lt % 1.1) / 1.1;
            const [ax, ay] = GRID[i], out = i % 2 === 0, wx = 650, wy = OW.y + OW.h;
            const x = out ? lerp(wx, ax, u) : lerp(ax, wx, u), y = out ? lerp(wy, ay - AR, u) : lerp(ay - AR, wy, u);
            g.save(); g.translate(x, y); g.rotate(0.1 * Math.sin(u * 6)); MKD.rr(g, -36, -24, 72, 48, 6); MKD.fs(g, '#FFFFFF', 3.4); g.beginPath(); g.moveTo(-36, -24); g.lineTo(0, 4); g.lineTo(36, -24); g.lineWidth = 3; g.strokeStyle = INK; g.stroke(); g.restore();
          }
          // the reviews: two violet reviewer windows pop out of the orchestrator's right edge on "runs the reviews"
          [[REV1, 1390], [REV2, 1650]].forEach(([who, x], i) => { const t0 = T.runs + 0.1 + i * 0.18; if (t < t0) return;
            const k = seg(t, t0, t0 + 0.45, 'outBack'); g.save(); g.globalAlpha *= clamp(k * 2, 0, 1);
            const px = lerp(OW.x + OW.w - 60, x, k), py = lerp(OW.y + 150, 200, k); g.translate(px, py); g.scale(0.4 + 0.6 * k, 0.4 + 0.6 * k); g.translate(-px, -py);
            MK.reviewer(g, who, px, py, 0.7, { work: 0 }); g.restore(); });
          if (t > T.runs + 0.6) MKD.slideIn(g, t, T.runs + 0.6, 0, 20, () => MK.chip(g, 'reviewers', 1520, 330, { px: 48, color: '#5A4A78' }));
        } },
      // ---------------------------------------------------------------- a fresh reviewer
      { at: T.reviewers, name: 'a fresh reviewer: a new Claude Code window slides in, its history blank beside the team\'s full windows; a "?" inside it on "never seen"; you point it out', in: 'cut', push: { from: 1.0, to: 1.02, x: 960, y: 600 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, BG);
          // the team's windows, full of the work they have seen
          [[TEAM[0][0], 250, 330], [TEAM[2][0], 520, 330], [TEAM[3][0], 385, 560]].forEach(([who, x, y]) => MK.agent(g, who, x, y, 82, null, { work: 1 }));
          MK.chip(g, 'the team', 385, 760, { px: 48, color: MK.AGENT_CHIP });
          // the fresh reviewer: a new window slides in from the right, nothing typed in it yet
          const k = seg(t, T.reviewers + 0.05, T.reviewers + 0.7, 'outCubic'), rx = lerp(2400, 1420, k);
          MK.reviewer(g, REV1, rx, 460, 2.2, { work: 0, role: 'fresh reviewer', px: 48, chipS: 1, upper: false });
          MKD.popAt(g, t, T.never, rx, 500, () => MKD.text(g, '?', rx, 500, { px: 190, weight: 900, color: '#FFFFFF', align: 'center', outline: 18 }));
          const pointing = t > T.reviewers + 0.7;
          hero(c, Object.assign({ x: 930, y: 1000, s: 0.6, face: 1, pose: pointing ? 'point' : 'stand', look: [1, -0.25], turn: 0.4, blinks: [T.never + 0.5] }, MKC.MOODS[t > T.never ? 'keen' : 'smile']));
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
      { at: T.lower, name: 'two reviewer windows side by side, each with its level; the pass mark on both on "The", a red ring round the lower on "lower"; on "counts" the higher dims and the lower is carried down to the bar', in: 'cut', push: { from: 1.0, to: 1.02, x: 960, y: 540 },
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, BG);
          // the rule, not a recorded pair: the levels carry no numbers (no real pair of two reviewers' scores exists to show)
          const P = 0.75, TW = 340, TH = 54, cnt = seg(t, T.counts - 0.05, T.counts + 0.35), pk = seg(t, T.lower + 0.1, T.lower + 0.4);
          const R = [[REV1, 560, 0.88, C.GREEN], [REV2, 1360, 0.6, C.ORANGE]], WY = 400, LY = 450;
          R.forEach(([who, x, v, col], i) => {
            g.save(); if (i === 0) g.globalAlpha *= 1 - 0.6 * cnt;
            MK.reviewer(g, who, x, WY, 2.0, { work: 0, role: 'reviewer', px: 48, chipS: 1 });
            const x0 = x - TW / 2, fill = seg(t, T.lower + i * 0.1, T.lower + 0.35 + i * 0.1, 'outCubic');
            MKD.rr(g, x0, LY - TH / 2, TW, TH, 12); MKD.fs(g, '#343A45', 3.4);
            if (fill > 0) { MKD.rr(g, x0, LY - TH / 2, Math.max(TH, TW * v * fill), TH, 12); MKD.fs(g, col, 3.4); }
            if (pk > 0) { g.globalAlpha *= pk; g.setLineDash([10, 8]); line(g, x0 + TW * P, LY - TH / 2 - 22, x0 + TW * P, LY + TH / 2 + 22, 6, '#7CD08A'); g.setLineDash([]); }
            g.restore();
          });
          // the lower one, ringed in red on "lower"
          const rk = seg(t, T.lowerW, T.lowerW + 0.3);
          if (rk > 0) { g.save(); g.beginPath(); g.ellipse(1360, LY, TW / 2 + 64, TH / 2 + 42, 0, -Math.PI / 2, -Math.PI / 2 + Math.PI * 2 * rk); g.lineWidth = 9; g.strokeStyle = C.RED; g.lineCap = 'round'; g.stroke(); g.restore(); }
          // on "counts", the lower level is carried down to the bar: the pass mark across it, the level short of it
          const BX = 460, BW = 1000, BY = 860;
          const bk = seg(t, T.counts, T.counts + 0.5, 'inOutCubic');
          if (bk > 0) {
            g.save(); g.globalAlpha *= clamp(bk * 3, 0, 1); MKD.rr(g, BX, BY - 36, BW, 72, 16); MKD.fs(g, '#FFFFFF', 4.6);
            g.setLineDash([22, 14]); line(g, BX + BW * P, BY - 70, BX + BW * P, BY + 70, 7, C.GREEN); g.setLineDash([]);
            MKD.text(g, 'pass', BX + BW * P, BY - 106, { px: 52, weight: 900, color: C.GREEN, align: 'center' }); g.restore();
            // the orange level flies from the ringed window down into the bar
            const lx = lerp(1360 - TW / 2, BX, bk), ly = lerp(LY, BY, bk), lw = lerp(TW * 0.6, BW * 0.6, bk), lh = lerp(TH, 56, bk);
            MKD.rr(g, lx, ly - lh / 2, lw, lh, 12); MKD.fs(g, C.ORANGE, 4);
          }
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
      { at: T.shipped, name: 'its thumbnail goes up on the shelf, beside the gaps said plainly; the director\'s chair takes the sign-off', in: 'cut', push: { from: 1.0, to: 1.02, x: 900, y: 540 },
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
      { at: T.between, name: 'short notes fill a big notebook (marks only); it slides aside for the screenplay, a line struck out', in: 'cut', push: { from: 1.0, to: 1.02, x: 960, y: 560 },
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
      { at: T.copy, name: 'Copy this: two flat rounds on a chart; stop; a note card goes to the director\'s chair', in: 'cut', push: { from: 1.0, to: 1.02, x: 960, y: 450 },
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
          MKD.popAt(g, t, T.stop, 1010, 170, () => { g.save(); g.translate(1010, 170); g.beginPath(); for (let i = 0; i < 8; i++) { const a = Math.PI / 8 + i * Math.PI / 4; g.lineTo(Math.cos(a) * 92, Math.sin(a) * 92); } g.closePath(); MKD.fs(g, C.RED, 5); MKD.text(g, 'STOP', 0, 4, { px: 52, weight: 900, color: '#FFFFFF', align: 'center' }); g.restore(); });
          // the note to the author's chair
          const ch = MK.chair(g, 1610, 790, 0.85, {});
          const nk = seg(t, T.tell, T.tell + 0.8, 'inOutCubic');
          if (nk > 0) MKD.note(g, lerp(1040, ch.seat[0], nk), lerp(420, ch.seat[1] - 40, nk) - Math.sin(nk * Math.PI) * 140, 0.8, { rot: lerp(-0.4, 0.05, nk) });
          const toChair = t > T.tell - 0.2;
          hero(c, { x: 1300, y: 790, s: 0.5, face: toChair ? 1 : -1, pose: t > T.stop && t < T.tell ? 'no' : toChair ? 'point' : 'stand', look: toChair ? [1, 0.3] : [1, -0.2], turn: 0.35, expr: t > T.stop - 0.1 && t < T.tell ? 'firm' : 'neutral', blinks: [T.copy + 1.0, T.two + 0.9] });
          MK.copyCard(c, "Two flat rounds? Stop. Say what's short.", T.tell, T.end - 0.05);
        } },
    ],
  });
})();
