/* C06 · TAKES IN CAPCUT ("Who pressed the button" to "planned a cut")
   The studio: Claude's package (the K04 prompt and its nine sheets) goes out of the laptop to a CapCut Video Studio screen on the
   wall, beside the author's chair; on "did" the author's cursor presses Generate; you wait. The take comes back on the monitor
   (beat 1's clip 1 as delivered, from its first second), named CapCut Video Studio and Seedance 2.5 4K. The route: K01–K03 in
   CapCut (05:08), H01 on HappyWan (45 s, about 05:47, never made), back to CapCut with K04 + K05 (about 06:10), the rule "Made
   in CapCut Video Studio" pulling it back. The studio again: Claude's 26 s | 19 s split of one 45 s bar, typed in Claude Code;
   the author's "> follow my 45-second line"; the split struck out, BEAT 1 · 45 s and BEAT 2 · 45 s; the "45 s | 45 s" card lands
   on the author's chair. Each beat's two clips as film strips (24.06 + 21.04 s, 22.08 + 23.07 s), the joins on the planned cuts
   at 24.0 and 22.0 s. Stills from tools/media/c06_07.sh (out/media/omc/c06_07/). */
(function () {
  'use strict';
  const P = 'out/media/omc/c06_07/';
  const M = { c_b1a_in: P + 'c_b1a_in.jpg' };
  // K04's nine sheets in their @Image order (prompts/K04_wanted.md)
  const K04 = ['C01_gingerbread_sheet', 'C02_reindeer-officers_sheet', 'C03_reindeer-child_sheet', 'C00_lineup', 'E01_village-side-street',
    'E02_bakery-window', 'E03_gate-and-hall-exterior', 'P04_cookies-and-bite', 'P02_red-gift'];
  K04.forEach((id, i) => { M['c_s_' + i] = 'out/media/omc/sheets/' + id + '.jpg'; });
  // the four raw clips as delivered (seconds, measured) and their strip frames (one every 2 s, at 1, 3, 5 ... s)
  const CL = { b1a: { dur: 24.064, n: 12 }, b1b: { dur: 21.042, n: 11 }, b2a: { dur: 22.08, n: 11 }, b2b: { dur: 23.072, n: 12 } };
  for (const k in CL) for (let i = 0; i < CL[k].n; i++) M['c_t_' + k + '_' + i] = P + 'c_t_' + k + '_' + i + '.jpg';
  MK.add(M);
  MK.addClips({ c_b1a: { src: 'out/media/film/B1_clip1_raw.mp4' } });

  const { W, Wend } = FILM.from(FILM.W('Who pressed the button'));
  const { seg, clamp, lerp } = FILM;
  const T = {
    open: W('Who pressed the button'), did: W('did'), capcut: W('CapCut'), withS: W('with Seedance'), seed: W('Seedance'),
    plan: W('The plan changed'), three: W('three times'), hour: W('an hour'), back: W('came back to CapCut'), rules: W('the rules say'), made: W('made in CapCut'),
    then: W('Then Claude made'), mistake: W('mistake'), ff1: W('forty-five seconds a beat'), split: W('Claude split'), t26: W('twenty-six'), t19: W('nineteen'),
    answer: W('answer'), follow: W('follow my'), so: W('So each beat'), author: W("The author's numbers"), law: W('law'),
    each: W('Each beat came back'), two: W('two clips'), joining: W('joining'), planned: W('planned a cut'), cut: Wend('planned a cut'),
  };
  T.ff2 = W('forty-five seconds', { after: T.so });
  T.end = FILM.W('Join the clips');
  const C = MKC.C, INK = '#1c1c1c', TEAL = '#3A8594', ORANGE = '#EC9547', RED = '#D14A44', PLUM = C.PLUM, DARK = '#2B2F36';
  const SAND = '#F3DDB6', SAND2 = '#F6E6C8';
  const fade = (g, a, fn) => { if (a <= 0) return; g.save(); g.globalAlpha *= Math.min(1, a); fn(); g.restore(); };

  // ---------------------------------------------------------------- the CapCut screen on the studio wall (drawn, generic)
  const MONW = [880, 96, 760, 428];
  const GEN = [MONW[0] + MONW[2] - 24 - 300, MONW[1] + MONW[3] - 24 - 70, 300, 70];   // the Generate button
  const LAND = () => T.open + 0.95;   // the package lands on the screen
  function capcutScreen(g, t) {
    const [x, y, w, h] = MONW;
    MK.rr(g, x - 22, y - 22, w + 44, h + 44, 24); MK.fs(g, '#2E323A', 4.6);
    g.save(); g.beginPath(); g.rect(x, y, w, h); g.clip();
    g.fillStyle = '#16191F'; g.fillRect(x, y, w, h); g.fillStyle = '#262B34'; g.fillRect(x, y, w, 72);
    fade(g, seg(t, T.capcut, T.capcut + 0.35), () => MKC.text(g, 'CapCut Video Studio', x + 28, y + 37, { px: 48, weight: 900, color: '#F2F4F7' }));
    // the prompt (a page headed K04) and the nine sheets, landing with the package
    const kp = seg(t, LAND(), LAND() + 0.3);
    if (kp > 0) {
      g.save(); g.globalAlpha *= kp; const px = x + 24, py = y + 94 + (1 - kp) * 30;
      MK.rr(g, px, py, 220, 310, 10); MK.fs(g, '#FFFDF8', 3.4);
      MKC.text(g, 'K04', px + 22, py + 42, { px: 52, weight: 900, color: PLUM });
      for (let i = 0; i < 6; i++) { MK.rr(g, px + 22, py + 92 + i * 34, i === 5 ? 110 : 176, 14, 7); g.fillStyle = '#C9C2B8'; g.fill(); }
      g.restore();
    }
    K04.forEach((id, i) => {
      const k = seg(t, LAND() + 0.1 + i * 0.05, LAND() + 0.35 + i * 0.05); if (k <= 0) return;
      MKC.still(g, 'c_s_' + i, x + 268 + (i % 3) * 132, y + 94 + Math.floor(i / 3) * 78, 124, 70, { frame: 'none', alpha: k });
    });
    // the Generate button: pressed on "did", then the generation's progress fills it
    const [bx, by, bw, bh] = GEN, pressed = t >= T.did, prog = seg(t, T.did + 0.3, T.withS);
    MK.rr(g, bx, by + (pressed ? 4 : 0), bw, bh, 16); MK.fs(g, pressed ? '#3558B8' : '#4C7DF0', 3.4);
    if (prog > 0) { g.save(); MK.rr(g, bx, by + 4, bw, bh, 16); g.clip(); g.fillStyle = '#7FA2F7'; g.fillRect(bx, by + 4, bw * prog, bh); g.restore(); }
    MKC.text(g, 'Generate', bx + bw / 2, by + bh / 2 + (pressed ? 4 : 0), { px: 48, weight: 900, color: '#FFFFFF', align: 'center' });
    g.restore();
    g.beginPath(); g.rect(x, y, w, h); g.lineWidth = 2.8; g.strokeStyle = INK; g.stroke();
  }

  // ---------------------------------------------------------------- the route (lanes, cards)
  const LANE = { hw: 330, cc: 690 };
  function laneBand(g, y, label, col) {
    g.save(); g.fillStyle = 'rgba(255,255,255,0.38)'; g.fillRect(0, y - 95, 1920, 190); g.restore();
    MK.chip(g, label, 90, y - 130, { px: 48, color: col, align: 'left' });
  }
  function nodeCard(g, x, y, title, time, col, k) {
    if (k <= 0) return; const s = MKC.pop(k), w = 390, h = 176;
    g.save(); g.globalAlpha *= Math.min(1, k * 3); g.translate(x, y); g.scale(s, s);
    MK.rr(g, -w / 2 + 10, -h / 2 + 12, w, h, 20); g.fillStyle = 'rgba(28,28,28,0.18)'; g.fill();
    MK.rr(g, -w / 2, -h / 2, w, h, 20); MK.fs(g, '#FFFDF8', 4.6);
    g.save(); MK.rr(g, -w / 2, -h / 2, w, h, 20); g.clip(); g.fillStyle = col; g.fillRect(-w / 2, -h / 2, w, 26); g.restore();
    MKC.text(g, title, 0, -12, { px: 60, weight: 900, color: INK, align: 'center' });
    MKC.text(g, time, 0, 54, { px: 48, weight: 800, color: '#5A6472', align: 'center' });
    g.restore();
  }
  function smallStamp(g, text, x, y, k, col) {   // a rubber stamp lands: big and faint to its size, tilted
    if (k <= 0) return; const e = 1 - Math.pow(1 - Math.min(1, k), 3), s = 1 + 0.6 * (1 - e);
    g.save(); g.globalAlpha *= Math.min(1, k * 3); g.translate(x, y); g.rotate(-0.12); g.scale(s, s);
    g.font = "900 52px 'Nunito', 'Inter', sans-serif"; const w = g.measureText(text).width + 50;
    g.beginPath(); g.roundRect(-w / 2, -40, w, 80, 12); g.fillStyle = 'rgba(255,255,255,0.92)'; g.fill(); g.lineWidth = 7; g.strokeStyle = col; g.stroke();
    g.fillStyle = col; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(text, 0, 4); g.restore();
  }

  // ---------------------------------------------------------------- the 45 s bars on the studio wall
  const BX = 980, BW = 820, PXS = BW / 45;
  function bar(g, y, h, segs, o) {   // segs: [[from s, to s, colour, label]]
    o = o || {}; g.save(); if (o.a != null) g.globalAlpha *= o.a; if (o.dx) g.translate(o.dx, 0);
    MK.rr(g, BX + 8, y + 10, BW, h, 14); g.fillStyle = 'rgba(28,28,28,0.16)'; g.fill();
    segs.forEach(([a, b, col, label]) => {
      g.save(); MK.rr(g, BX, y, BW, h, 14); g.clip(); g.fillStyle = col; g.fillRect(BX + a * PXS, y, (b - a) * PXS, h); g.restore();
      if (label) MKC.text(g, label, BX + (a + b) / 2 * PXS, y + h / 2 + 2, { px: o.px || 60, weight: 900, color: '#FFFFFF', align: 'center', outline: true });
    });
    for (let i = 1; i < segs.length; i++) { const x = BX + segs[i][0] * PXS; g.beginPath(); g.moveTo(x, y - 14); g.lineTo(x, y + h + 14); g.lineWidth = 8; g.strokeStyle = '#FFFFFF'; g.stroke(); g.lineWidth = 3.4; g.strokeStyle = INK; g.stroke(); }
    MK.rr(g, BX, y, BW, h, 14); MK.fs(g, null, 4.6);
    g.restore();
  }
  // the card on the author's chair: 45 s | 45 s, flying from the bars on "The author's numbers" and landing on "law"
  function chairCard(g, ch, t) {
    const t0 = T.author + 0.1, t1 = T.law; if (t < t0) return;
    const u = FILM.ease.inOutCubic(seg(t, t0, t1)), land = seg(t, t1, t1 + 0.25);
    const x = lerp(BX + BW / 2, ch.back[0], u), y = lerp(330, ch.back[1] + 2, u) - Math.sin(u * Math.PI) * 60;
    const s = lerp(1.15, 1, u) * (1 + 0.08 * Math.sin(land * Math.PI)), w = 400, h = 104;
    g.save(); g.globalAlpha *= seg(t, t0, t0 + 0.2); g.translate(x, y); g.rotate(lerp(0.05, -0.05, u)); g.scale(s, s);
    MK.rr(g, -w / 2 + 8, -h / 2 + 10, w, h, 14); g.fillStyle = 'rgba(28,28,28,0.22)'; g.fill();
    MK.rr(g, -w / 2, -h / 2, w, h, 14); MK.fs(g, '#FFF3D6', 4.6);
    MKC.text(g, '45 s | 45 s', 0, 4, { px: 64, weight: 900, color: INK, align: 'center' });
    g.restore();
  }
  // Claude Code on the laptop: Claude's split (typed on the words), then the author's answer (typed from "follow")
  function splitTerm(t) {
    const L = [], typ = (s, t0, cps) => s.slice(0, Math.max(0, Math.floor((t - t0) * (cps || 22))));
    if (t >= T.t26) L.push({ who: 'claude', text: typ('K04 26 s', T.t26) });
    if (t >= T.t19) L.push({ who: 'claude', text: typ('K05 19 s', T.t19) });
    if (t >= T.follow) { const s = typ('follow my\n45-second line', T.follow, 12); L.push({ who: 'author', text: s }); }
    return L;
  }

  // ---------------------------------------------------------------- the film strips
  const SX = 200, SPX = 1520 / 45.2;   // the strips' left edge and scale (px a second)
  const K04CUTS = [5, 10, 13, 19, 24, 28, 34, 39], K05CUTS = [5, 10, 17, 22, 31, 37];
  function strip(g, key, s0, dur, y, h, dx) {   // one clip's strip from s0 (beat seconds), a frame per cell, the nearest 2 s frame
    const x0 = SX + s0 * SPX + dx, w = dur * SPX, cw = h * 16 / 9, n = CL[key].n;
    g.save(); g.beginPath(); g.rect(x0, y, w, h); g.clip(); g.fillStyle = '#111'; g.fillRect(x0, y, w, h);
    for (let cx = 0; cx < w; cx += cw) {
      const tc = (cx + cw * 0.35) / SPX, i = clamp(Math.round((tc - 1) / 2), 0, n - 1), im = MK.img['c_t_' + key + '_' + i];
      if (im) g.drawImage(im, x0 + cx, y, cw, h);
      g.beginPath(); g.moveTo(x0 + cx, y); g.lineTo(x0 + cx, y + h); g.lineWidth = 3; g.strokeStyle = '#111'; g.stroke();
    }
    g.restore();
    MK.rr(g, x0, y, w, h, 6); MK.fs(g, null, 4.6);
  }
  function beatRow(g, t, o) {   // o: y, label, at, clips [[key, s0, dur, label]], cuts, planned (the matching cut), join
    const h = 170, a = MKC.slideIn(t, o.at, 0.4);
    fade(g, a, () => MK.chip(g, o.label, SX, o.y - 62, { px: 52, align: 'left', color: o.col }));
    o.clips.forEach(([key, s0, dur, lab], i) => {
      const k = MKC.slideIn(t, T.each + 0.3 + o.delay + i * 0.35, 0.45); if (k <= 0) return;
      fade(g, k * 2, () => strip(g, key, s0, dur, o.y, h, (1 - k) * (i ? 260 : -260)));
      const kl = seg(t, T.two + 0.32 + o.delay + i * 0.15, T.two + 0.62 + o.delay + i * 0.15);
      fade(g, kl, () => MK.chip(g, lab, SX + (s0 + dur / 2) * SPX, o.y + h + 56, { px: 48, color: i ? '#5A6472' : DARK }));
    });
    // the prompt's planned cuts, dashed through the strip, from "planned"; the one at the join lit
    const kc = seg(t, T.planned, T.planned + 0.3);
    if (kc > 0) {
      g.save(); g.globalAlpha *= kc; g.setLineDash([14, 12]);
      o.cuts.forEach(s => { if (s === o.planned) return; const x = SX + s * SPX; g.beginPath(); g.moveTo(x, o.y - 18); g.lineTo(x, o.y + h + 18); g.lineWidth = 5; g.strokeStyle = 'rgba(28,28,28,0.55)'; g.stroke(); });
      g.restore();
    }
    // the join: white, from "joining"; the planned cut at it, yellow, from "planned"
    const xj = SX + o.join * SPX, kj = seg(t, T.joining, T.joining + 0.3);
    if (kj > 0) { g.save(); g.globalAlpha *= kj; g.beginPath(); g.moveTo(xj, o.y - 30); g.lineTo(xj, o.y + h + 30); g.lineWidth = 12; g.strokeStyle = INK; g.stroke(); g.lineWidth = 6; g.strokeStyle = '#FFFFFF'; g.stroke(); g.restore(); }
    MKC.ring(g, xj, o.y + h / 2, 70, h / 2 + 20, seg(t, T.cut - 0.1, T.cut + 0.35), { color: '#FFD04A', lw: 10 });
    if (kc > 0) {
      const xp = SX + o.planned * SPX; g.save(); g.globalAlpha *= kc; g.setLineDash([16, 10]);
      g.beginPath(); g.moveTo(xp, o.y - 34); g.lineTo(xp, o.y + h + 34); g.lineWidth = 7; g.strokeStyle = '#FFD04A'; g.stroke(); g.restore();
      fade(g, kc, () => MK.chip(g, 'planned cut ' + o.planned.toFixed(1) + ' s', xp, o.y - 66, { px: 48, color: '#B07A2A' }));
    }
  }

  FILM.seq({
    id: 'C06', title: 'Takes in CapCut', chapter: 'Takes in CapCut', from: T.open,
    sound(S) {
      S.cue('send', T.open + 0.2, { x: 700 });
      S.cue('click', T.did, { x: 1460 });
      S.cue('pen_route', T.plan + 0.3, { x: 860 });
      S.cue('wrong', T.split + 0.25, { x: 1400 });
      S.cue('pen_cross', T.so, { x: 1400 });
      S.cue('card_land_2', T.law, { x: 1330 });
      S.cue('track_slide', T.two, { x: 960 });
    },
    shots: [
      { at: T.open, name: 'the studio: Claude\'s package (K04 and its nine sheets) goes from the laptop to the CapCut screen on the wall; on "did" the author\'s cursor presses Generate; you wait',
        in: { type: 'wipe', dir: 'right' }, push: { from: 1.0, to: 1.03, x: 1150, y: 420 },
        draw(c) {
          const g = c.g, t = c.t;
          const A = MK.studio(c, { desk: { w: 790 }, laptop: { cx: 440, sw: 520, sh: 325, screen: (q, r) => MK.term(q, r.x - 4, r.y - 4, r.w + 8, r.h + 8, { title: '', px: 48,
            lines: [{ who: 'claude', text: 'K04 package' }, { who: 'out', text: 'prompt\n9 images' }] }) },
            onDesk: (q) => capcutScreen(q, t), chair: { x: 1250, s: 0.8 } });
          // the package: out of the laptop, up and across to the screen
          const p0 = T.open + 0.2, u = seg(t, p0, LAND(), 'inOutCubic');
          if (t > p0 && u < 1) MKC.icon(g, 'package', lerp(440, 1160, u), lerp(520, 330, u) - Math.sin(u * Math.PI) * 150, 0.5);
          const look = t < p0 + 0.3 ? [-1, -0.1] : [-0.7, -0.9];
          MKC.hero(c, { x: 1790, y: A.hero.y, s: 0.62, face: -1, mood: t > T.did + 0.2 ? 'smile' : 'keen', look, turn: 0.35 });
          MKC.cursorTap(c, GEN[0] + GEN[2] / 2, GEN[1] + GEN[3] / 2 + 6, T.did, { lead: 0.8, hold: 0.9, s: 1.2, dx: 240, dy: 230 });
          STAGE.chapterCard(c, T.open + 0.05, T.open + 1.9, 'Takes in CapCut');
        } },
      { at: T.withS, name: 'the take comes back on the monitor: beat 1\'s clip 1 as delivered (picture only); CapCut Video Studio, then Seedance 2.5 4K',
        in: { type: 'cut' },
        clips: [{ name: 'c_b1a', rect: [300, 96, 1120, 630], srcIn: 0.5, audio: false, poster: 'c_b1a_in' }],
        draw(c) {
          const g = c.g, t = c.t;
          MKB.bg(c, SAND2);
          MKC.clip(c, { bezel: 'monitor', stand: true });
          MK.chip(g, 'CapCut Video Studio', 600, 930, { px: 52, color: TEAL });
          fade(g, MKC.slideIn(t, T.seed, 0.35), () => MK.chip(g, 'Seedance 2.5 4K', 1170, 930 + (1 - MKC.slideIn(t, T.seed, 0.35)) * 30, { px: 52, color: ORANGE }));
          MKC.hero(c, { x: 1700, y: 1012, s: 0.62, face: -1, mood: 'smile', look: [-1, -0.5], turn: 0.35 });
        } },
      { at: T.plan, name: 'the route: K01–K03 in CapCut (05:08), H01 on HappyWan (45 s, about 05:47, never made), back to CapCut with K04 + K05 (about 06:10); the rule pulls it back',
        in: { type: 'cut' }, push: { from: 1.0, to: 1.03, x: 960, y: 520 },
        draw(c) {
          const g = c.g, t = c.t;
          MKB.bg(c, SAND);
          laneBand(g, LANE.hw, 'HAPPYWAN', PLUM); laneBand(g, LANE.cc, 'CAPCUT', TEAL);
          const N = [[620, LANE.cc, 'K01–K03', '05:08', T.plan + 0.1, TEAL], [1060, LANE.hw, 'H01 · 45 s', 'about 05:47', T.three, PLUM], [1500, LANE.cc, 'K04 + K05', 'about 06:10', T.back, TEAL]];
          MKC.arrow(g, N[0][0] + 120, N[0][1] - 95, N[1][0] - 200, N[1][1] + 10, seg(t, T.plan + 0.35, T.three), { color: ORANGE, bend: -0.12 });
          MKC.arrow(g, N[1][0] + 200, N[1][1] + 10, N[2][0] - 120, N[2][1] - 95, seg(t, T.back - 0.45, T.back + 0.05), { color: ORANGE, bend: -0.12 });
          N.forEach(([x, y, ti, tm, at, col]) => nodeCard(g, x, y, ti, tm, col, seg(t, at, at + 0.35)));
          smallStamp(g, 'NEVER MADE', N[1][0], N[1][1] + 158, seg(t, T.back - 0.3, T.back - 0.08), RED);
          // about an hour, under the CapCut lane: 05:08 to about 06:10
          const kh = seg(t, T.hour, T.hour + 0.4);
          if (kh > 0) {
            g.save(); g.globalAlpha *= kh; const y = 880; g.beginPath(); g.moveTo(N[0][0], y - 26); g.lineTo(N[0][0], y); g.lineTo(lerp(N[0][0], N[2][0], kh), y); if (kh >= 1) g.lineTo(N[2][0], y - 26);
            g.lineWidth = 7; g.strokeStyle = DARK; g.lineCap = 'round'; g.lineJoin = 'round'; g.stroke(); g.restore();
            fade(g, seg(t, T.hour + 0.2, T.hour + 0.5), () => MK.chip(g, 'about 1 hour', (N[0][0] + N[2][0]) / 2, 880, { px: 48, color: DARK }));
          }
          // the rule: Made in CapCut Video Studio (the competition's own words), ticked on "made in CapCut"; it points back to CapCut
          const kr = MKC.slideIn(t, T.rules, 0.4);
          if (kr > 0) {
            g.save(); g.globalAlpha *= Math.min(1, kr * 2); g.translate((1 - kr) * 300, 0);
            const x = 1350, y = 70, w = 500, h = 240;
            MK.rr(g, x + 10, y + 12, w, h, 20); g.fillStyle = 'rgba(28,28,28,0.18)'; g.fill(); MK.rr(g, x, y, w, h, 20); MK.fs(g, '#FFFDF8', 4.6);
            MKC.text(g, 'THE RULES', x + 32, y + 50, { px: 52, weight: 900, color: PLUM });
            fade(g, seg(t, T.made, T.made + 0.3), () => { MKC.text(g, 'Made in CapCut', x + 100, y + 128, { px: 48, weight: 800 }); MKC.text(g, 'Video Studio', x + 100, y + 186, { px: 48, weight: 800 }); });
            if (t > T.made + 0.15) MKC.icon(g, 'check', x + 56, y + 130, 0.8 * MKC.pop(seg(t, T.made + 0.15, T.made + 0.45)));
            g.restore();
            MKC.arrow(g, 1560, 330, N[2][0] + 40, N[2][1] - 100, seg(t, T.made + 0.3, T.made + 0.8), { color: TEAL, bend: 0.15 });
          }
        } },
      { at: T.then, name: 'the studio: one 45 s bar; Claude splits it 26 s | 19 s (typed in Claude Code); the author\'s "follow my 45-second line"; the split struck out, BEAT 1 · 45 s and BEAT 2 · 45 s; the 45 s | 45 s card lands on the author\'s chair',
        in: { type: 'cut' }, push: { from: 1.0, to: 1.04, x: 1250, y: 420 },
        draw(c) {
          const g = c.g, t = c.t;
          const A = MK.studio(c, { desk: true, laptop: { screen: (q, r) => MK.term(q, r.x - 4, r.y - 4, r.w + 8, r.h + 8, { title: '', px: 48, lines: splitTerm(t), cursor: true }) },
            chair: true, onChair: (q, ch) => chairCard(q, ch, t) });
          // the 45 s bar, then Claude's split; struck out on "So"; each beat 45 s
          const kb = MKC.slideIn(t, T.ff1, 0.4), ks = seg(t, T.split + 0.2, T.split + 0.5), strike = seg(t, T.so, T.so + 0.35), dim = seg(t, T.so + 0.4, T.so + 0.8);
          if (kb > 0) {
            const segs = ks <= 0 ? [[0, 45, TEAL, '45 s']] : [[0, 26, TEAL, t >= T.t26 ? '26 s' : ''], [26, 45, ORANGE, t >= T.t19 ? '19 s' : '']];
            bar(g, 110, 96, segs, { a: Math.min(1, kb * 2) * (1 - 0.55 * dim), dx: (1 - kb) * 200 });
            if (strike > 0) { g.save(); g.lineCap = 'round'; g.beginPath(); g.moveTo(BX - 20, 170); g.lineTo(BX - 20 + (BW + 40) * strike, 146); g.lineWidth = 18; g.strokeStyle = INK; g.stroke(); g.lineWidth = 11; g.strokeStyle = RED; g.stroke(); g.restore(); }
          }
          [[0, 'BEAT 1 · 45 s', TEAL, 250], [1, 'BEAT 2 · 45 s', ORANGE, 360]].forEach(([i, lab, col, y]) => {
            const k = MKC.slideIn(t, T.ff2 + i * 0.15, 0.4); if (k > 0) bar(g, y, 84, [[0, 45, col, lab]], { a: Math.min(1, k * 2), dx: (1 - k) * 240, px: 52 });
          });
          // Claude's mistake, flagged over the laptop on "mistake" (gone once the split is struck out)
          const kw = seg(t, T.mistake, T.mistake + 0.35), kwo = seg(t, T.so + 0.4, T.so + 0.8);
          if (kw > 0 && kwo < 1) fade(g, 1 - kwo, () => MKC.icon(g, 'warn', A.laptop.x + A.laptop.w / 2, 226, 0.9 * MKC.pop(kw)));
          const mood = t < T.mistake ? 'keen' : t < T.split ? 'oops' : t < T.answer ? 'doubt' : t < T.law ? 'keen' : 'smile';
          const look = t < T.ff1 ? [-1, 0.1] : t < T.author ? [-0.4, -1] : [-1, -0.2];
          MKC.hero(c, { x: A.hero.x, y: A.hero.y, s: A.hero.s, face: -1, mood, pose: t > T.law + 0.1 ? 'point' : 'stand', look, turn: 0.35 });
        } },
      { at: T.each, name: 'each beat\'s two clips as film strips (24.06 + 21.04 s, 22.08 + 23.07 s); the joins land on the prompt\'s planned cuts at 24.0 and 22.0 s',
        in: { type: 'cut' }, push: { from: 1.0, to: 1.02, x: 960, y: 520 },
        draw(c) {
          const g = c.g, t = c.t;
          MKB.bg(c, SAND2);
          beatRow(g, t, { y: 250, label: 'BEAT 1', col: TEAL, at: T.each, delay: 0, join: 24.064, planned: 24, cuts: K04CUTS,
            clips: [['b1a', 0, CL.b1a.dur, 'CLIP 1 · 24.06 s'], ['b1b', 24.064, CL.b1b.dur, 'CLIP 2 · 21.04 s']] });
          beatRow(g, t, { y: 680, label: 'BEAT 2', col: ORANGE, at: T.each + 0.2, delay: 0.3, join: 22.08, planned: 22, cuts: K05CUTS,
            clips: [['b2a', 0, CL.b2a.dur, 'CLIP 1 · 22.08 s'], ['b2b', 22.08, CL.b2b.dur, 'CLIP 2 · 23.07 s']] });
        } },
    ],
  });
})();
