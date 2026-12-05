/* making-of staging helpers owned by team member F (G01, "A game trailer in code"; see design/BUILD.md). Global MKF.
   Drawn in the kits' look (flat fills, an even ink outline, Nunito), from t, nothing random:
     MKF.DATA                              the opening film's real numbers (see below): both timelines, the working takes' lengths, the
                                           effects, the code sounds
     MKF.rail(c, i, t0)                    the chapter's step rail (script, working voice, timeline, scenes, final voice, re-time,
                                           music, effects, render): step i lit, its name beside it (screen space, drawn last)
     MKF.ruler(g, x, y, w, o)              the film as a ruler: every narration line a block at its real place; o.k 0..1 slides all
                                           of them from the working voice's placement (3:49) to the final voice's (4:01)
     MKF.take(g, x, y, id, dur, o)         a narration take: its id, a bar as long as the take, its length in seconds (o.durText)
     MKF.gameScene(g, x, y, w, h, o)       a game, running, drawn in the kit's style (dusk sky, hills, a castle, pines, a health
                                           bar and a minimap): it stands for "a game"; the Crownfall village's picture is private
     MKF.brackets, MKF.gameWindow, MKF.nib, MKF.inkStroke                 the two ways' panels (a viewfinder round a small game
                                           window; a pen nib over a canvas); MKF.movieCam, MKF.hook (the capture wired into the game)
     MKF.slate(g, x, y, w, h, o)           a film slate with an empty screen; MKF.clockFace; MKF.blankCards (pale blank frames that
                                           drift in slow zooms and crossfade under a frosted pane and C07's padlock: a stills
                                           trailer that is not shown). MKF.hatch (no longer used on screen)
     MKF.box, MKF.thread, MKF.filmNote (the author's ask), MKF.verdictNote (the author's verdict on the effects: fewer, quieter),
     MKF.file, MKF.camIcon, MKF.keyboard, MKF.ghost, MKF.pic (a still as a cream print)
     MKF.laneVoice, MKF.laneMusic, MKF.laneCode, MKF.lane33               the mix lanes, from the real placements and levels
   Media names are prefixed f_ (registered by the sequence with MK.add; made by tools/media/f.sh). */
(function () {
  'use strict';
  const MKF = {};
  const INK = '#1c1c1c', TEAL = '#3A8594', TEAL_D = '#28606C', ORANGE = '#EC9547', CREAM = '#FFF6E6', PAPER = '#FFFFFF';
  const RED = '#D9443B', GREEN = '#4E9A5B', GOLD = '#F2C37A', SLATE = '#2E323A', VIOLET = '#8C6BC2', VIOLET_D = '#5E4692', GREY = '#8A909C';
  MKF.C = { INK, TEAL, TEAL_D, ORANGE, CREAM, PAPER, RED, GREEN, GOLD, SLATE, VIOLET, VIOLET_D, GREY };
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v)), lerp = (a, b, u) => a + (b - a) * u;
  const seg = (t, a, b, e) => FILM.seg(t, a, b, e);
  const { rr, fs, line, poly, text } = MKD;

  // ------------------------------------------------------------ data
  // Read from origin/main:claude-game/crownfall-intro (3 December 2026), rounded to 0.01 s:
  //   working / final: narration/<set>/placement.json (each line's start and end; lines L03 and L39 are cut) with the scene,
  //     YEAR 33 and title bounds that `node tools/build_timeline.js <set>` writes to film/timeline.js (final: the committed
  //     file; working: the same tool run on a copy). lines: [line number, start, end].
  //   sfx33: audio/sfx_plan.json placed as tools/mix.py places it (at_time, align) on the final timeline: [name, level in dB
  //     against the voice, start, length]. code9: the nine placements of the eight code-made sounds in tools/mix.py
  //     (the same list at commit e0b131f4, the cut the game ships): [name, start, length].
  //   LF: where the second music track starts (tools/mix.py). music: the two tracks' lengths.
  MKF.DATA = {"working":{"total":229.387,"studio":[0,8.6],"scenes":[[8,25.43],[25.43,51.13],[51.13,78.82],[78.82,105.81],[105.81,131.79],[131.79,174.95],[174.95,209.29]],"year33":[209.29,214.69],"title":[213.89,228.89],"lines":[[1,10.8,13.3],[2,13.62,15.77],[4,16.09,19.22],[5,19.54,22.62],[6,26.73,29.66],[7,29.98,34.7],[8,35.02,36.7],[9,37.02,41.55],[10,41.87,42.91],[11,43.23,49.73],[12,52.44,55.23],[13,55.55,60.27],[14,60.59,66.37],[15,66.69,69.64],[16,69.96,72.72],[17,73.04,75.92],[18,81.42,84.96],[19,85.28,87.96],[20,88.28,90.88],[21,91.2,92.48],[22,92.8,95.38],[23,95.7,99.06],[24,99.38,102.11],[25,107.11,108.69],[26,109.0,114.14],[27,114.46,118.73],[28,119.05,121.27],[29,121.59,126.06],[30,126.38,129.69],[31,133.79,136.09],[32,136.41,139.37],[33,139.69,142.14],[34,142.46,145.51],[35,145.83,149.43],[36,149.75,155.12],[37,155.44,158.45],[38,158.77,163.55],[40,163.87,166.1],[41,166.42,169.24],[42,169.56,172.75],[43,176.95,179.15],[44,179.47,182.8],[45,183.12,187.44],[46,188.25,189.86],[47,190.18,194.07],[48,194.39,199.35],[49,199.95,202.85],[50,203.17,206.09]]},"final":{"total":241.398,"studio":[0,8.6],"scenes":[[8,26.29],[26.29,54.13],[54.13,83.92],[83.92,112.78],[112.78,139.56],[139.56,185.14],[185.14,221.3]],"year33":[221.3,226.7],"title":[225.9,240.9],"lines":[[1,10.8,13.17],[2,13.49,15.92],[4,16.24,19.76],[5,20.08,23.49],[6,27.59,30.88],[7,31.2,36.04],[8,36.36,38.05],[9,38.37,44.29],[10,44.61,45.71],[11,46.03,52.73],[12,55.43,58.29],[13,58.61,63.99],[14,64.31,70.95],[15,71.27,74.28],[16,74.6,77.82],[17,78.14,81.02],[18,86.52,90.4],[19,90.72,93.35],[20,93.67,96.67],[21,96.99,98.35],[22,98.67,101.82],[23,102.14,105.75],[24,106.06,109.08],[25,114.08,115.75],[26,116.07,121.65],[27,121.97,126.03],[28,126.35,128.54],[29,128.86,133.75],[30,134.07,137.46],[31,141.56,143.77],[32,144.09,147.29],[33,147.61,150.19],[34,150.51,153.82],[35,154.14,157.94],[36,158.26,163.9],[37,164.22,167.71],[38,168.03,173.53],[40,173.85,176.25],[41,176.57,179.54],[42,179.86,182.94],[43,187.14,189.6],[44,189.92,193.75],[45,194.07,198.65],[46,199.45,201.12],[47,201.44,205.73],[48,206.05,211.34],[49,211.94,214.95],[50,215.27,218.1]]},"sfx33":[["pen",-9,0.5,4.82],["bloom",-8,4.2,2.93],["ink",-12,8.2,4.0],["whoosh_up",-10,11.6,1.89],["tear",-8,17.84,1.99],["dust",-11,20.28,2.99],["flames",-6,23.49,2.99],["crack",-9,27.94,1.96],["shatter",-4,29.59,3.0],["shards",-11,30.59,3.0],["war",-11,36.06,4.0],["rise",-9,46.63,3.94],["blade",-8,78.54,1.87],["wind",-11,83.52,9.95],["wingbeat",-8,88.52,2.99],["roar",-5,90.72,2.93],["strike",-4,92.12,1.89],["village_fire",-10,92.75,5.0],["cheer",-10,96.79,4.0],["chains",-7,98.67,5.0],["breath",-8,109.98,3.85],["gate",-8,125.43,1.95],["tear_banners",-6,129.46,2.47],["snuff",-6,133.95,1.99],["board",-5,141.56,3.81],["coin",-8,157.14,2.0],["chains_taut",-7,164.82,2.76],["fall",-6,174.15,1.93],["burn",-9,185.14,3.83],["muster",-13,186.84,6.0],["hearth",-11,198.95,9.97],["year33",-8,221.3,5.0],["title_boom",2,227.8,5.0]],"code9":[["pen",0.5,3.9],["tear",18.24,1.5],["crack",27.94,1.6],["shatter",29.59,3.4],["boom",29.59,5.0],["wind",83.42,14.0],["fire",184.94,10.0],["swell",223.9,7.0],["boom",227.8,5.0]],"LF":74.7,"music":[176.1175,168.84]};
  // each working take's own length, as the voice tool measured it (narration/working/lines.json "dur"): [line number, seconds]
  MKF.DATA.takes = [[1,2.505],[2,2.142],[4,3.13],[5,3.088],[6,2.94],[7,4.714],[8,1.68],[9,4.534],[10,1.032],[11,6.51],[12,2.794],[13,4.726],[14,5.775],[15,2.95],[16,2.758],[17,2.885],[18,3.54],[19,2.676],[20,2.599],[21,1.284],[22,2.574],[23,3.366],[24,2.725],[25,1.578],[26,5.131],[27,4.275],[28,2.215],[29,4.476],[30,3.313],[31,2.3],[32,2.957],[33,2.445],[34,3.055],[35,3.6],[36,5.366],[37,3.008],[38,4.787],[40,2.23],[41,2.814],[42,3.195],[43,2.195],[44,3.333],[45,4.325],[46,1.616],[47,3.888],[48,4.964],[49,2.896],[50,2.918]];
  MKF.fmt = s => Math.floor(s / 60) + ':' + String(Math.floor(s % 60)).padStart(2, '0');

  // ------------------------------------------------------------ the step rail
  MKF.STEPS = ['script', 'working voice', 'timeline', 'scenes', 'final voice', 're-time', 'music', 'effects', 'render'];
  MKF.rail = function (c, i, t0) {
    const g = c.g, t = c.t, x = 80, y = 100, k = t0 == null ? 1 : seg(t, t0 + 0.1, t0 + 0.5, 'outCubic');
    g.save(); c.screen();
    for (let j = 0; j < MKF.STEPS.length; j++) {
      const cx = x + 16 + j * 42, cur = j === i;
      if (j > 0) line(g, cx - 42 + 13, y, cx - 13, y, 5, j <= i ? TEAL_D : 'rgba(28,28,28,0.28)');
      g.beginPath(); g.arc(cx, y, cur ? 12 + 4 * k : 11, 0, 7); fs(g, cur ? ORANGE : j < i ? TEAL : '#FFFDF6', 3.4);
    }
    g.globalAlpha *= clamp(k * 2, 0, 1); MK.chip(g, MKF.STEPS[i], x + MKF.STEPS.length * 42 + 12 - (1 - k) * 40, y, { px: 48, color: ORANGE, align: 'left' });
    g.restore();
  };

  // ------------------------------------------------------------ the ruler
  // The whole film across w px (0 to 4:01). o.k morphs working -> final; o.n line blocks placed so far (fractional: the last
  // one drops in); o.scenes 0..1 the bands under the lines (studio card, scenes 1-7, YEAR 33, title); o.lit a line number;
  // o.cards the three card names under the bands; o.total shows the running length at the film's end.
  MKF.ruler = function (g, x, y, w, o) {
    o = o || {}; const A = MKF.DATA.working, B = MKF.DATA.final, k = clamp(o.k || 0, 0, 1), pps = w / B.total;
    const mix = (a, b) => lerp(a, b, k), X = t => x + t * pps, hb = o.h || 96, hs = o.hs == null ? 62 : o.hs, n = o.n == null ? 99 : o.n, sk = o.scenes == null ? 1 : o.scenes;
    const total = mix(A.total, B.total), H = hb + (hs ? hs + 12 : 0);
    rr(g, x - 12, y - 12, w + 24, H + 24, 14); fs(g, o.bg || '#FFFDF6', 4.6);
    g.save(); rr(g, x - 10, y - 10, w + 20, H + 20, 12); g.clip();
    g.fillStyle = 'rgba(28,28,28,0.10)'; g.fillRect(X(total), y - 12, x + w + 14 - X(total), H + 24);       // past the film's end
    for (let m = 1; m <= 4; m++) line(g, X(m * 60), y - 12, X(m * 60), y + H + 12, 2, 'rgba(28,28,28,0.16)');   // a mark a minute
    if (hs && sk > 0) {
      const by = y + hb + 12, band = (a, b, col, label) => { const x0 = X(a), x1 = X(b); g.fillStyle = col; g.fillRect(x0, by, x1 - x0, hs); g.lineWidth = 2.4; g.strokeStyle = INK; g.strokeRect(x0, by, x1 - x0, hs);
        if (label) text(g, label, (x0 + x1) / 2, by + hs / 2 + 2, { px: Math.min(48, Math.round(hs * 0.84)), weight: 900, color: '#5E4E33', align: 'center' }); };
      g.globalAlpha = clamp(sk * 12, 0, 1); band(A.studio[0], A.studio[1], '#B9C0C9');
      A.scenes.forEach((s, i) => { g.globalAlpha = clamp(sk * 12 - 1 - i, 0, 1); if (g.globalAlpha > 0) band(mix(s[0], B.scenes[i][0]), mix(s[1], B.scenes[i][1]), i % 2 ? '#EAD3AC' : '#F6E6C8', String(i + 1)); });
      g.globalAlpha = clamp(sk * 12 - 9, 0, 1); if (g.globalAlpha > 0) { band(mix(A.title[0], B.title[0]), mix(A.title[1], B.title[1]), '#F2C37A'); band(mix(A.year33[0], B.year33[0]), mix(A.year33[1], B.year33[1]), '#D99A3D'); }
      g.globalAlpha = 1;
    }
    A.lines.forEach((la, i) => {
      const a = clamp(n - i, 0, 1); if (a <= 0) return; const lb = B.lines[i], x0 = X(mix(la[1], lb[1])), x1 = X(mix(la[2], lb[2])), lit = o.lit === la[0];
      g.globalAlpha = a; rr(g, x0, y - (1 - FILM.ease.outCubic(a)) * 70, Math.max(5, x1 - x0 - 1), hb, 5); fs(g, lit ? ORANGE : (o.color || TEAL), lit ? 3.4 : 2.2); g.globalAlpha = 1;
    });
    g.restore();
    rr(g, x - 12, y - 12, w + 24, H + 24, 14); fs(g, null, 4.6);
    if (o.cards && hs) {
      const ly = y + H + 52, a = clamp(o.cards, 0, 1); g.save(); g.globalAlpha *= a;
      const tag = (s, tx, ax, align) => { line(g, ax, y + H + 12, ax, ly - 26, 3.4, INK); text(g, s, tx, ly, { px: 48, weight: 900, color: '#4A4F59', align }); };
      tag('studio card', x, X(4.3), 'left'); tag('YEAR 33', X(mix(A.year33[0], B.year33[0])) - 16, X(mix((A.year33[0] + A.year33[1]) / 2, (B.year33[0] + B.year33[1]) / 2)) - 8, 'right');
      tag('title', X(mix(A.title[1], B.title[1])) + 6, X(mix((A.title[0] + A.title[1]) / 2, (B.title[0] + B.title[1]) / 2)) + 22, 'right');
      g.restore();
    }
    if (o.total) { const tx = X(total); line(g, tx, y - 74, tx, y + H + 12, 6, INK); line(g, tx, y - 74, tx, y + H + 12, 3, ORANGE);
      MK.chip(g, MKF.fmt(total + 0.02), Math.min(tx + 14, x + w + 12), y - 62, { px: o.totalPx || 60, color: ORANGE, align: 'right' }); }
    const lineX = id => { const i = A.lines.findIndex(l => l[0] === id); return [X(mix(A.lines[i][1], B.lines[i][1])), X(mix(A.lines[i][2], B.lines[i][2]))]; };
    return { X, total, pps, lineX, y, hb, H };
  };
  // a line's start on the two timelines (seconds), mixed by k
  MKF.lineAt = (id, k) => { const D = MKF.DATA, i = D.working.lines.findIndex(l => l[0] === id); return lerp(D.working.lines[i][1], D.final.lines[i][1], clamp(k, 0, 1)); };

  // ------------------------------------------------------------ a narration take
  // its id on a chip, a bar as long as the take (o.pps px a second) carrying a drawn voice pattern, its length in seconds
  MKF.take = function (g, x, y, id, dur, o) {
    o = o || {}; const pps = o.pps || 150, w = dur * pps, h = o.h || 76, bx = x + (o.idW || 150);
    MK.chip(g, id, x, y + h / 2, { px: o.px || 48, color: o.chip || SLATE, align: 'left' });
    rr(g, bx + 6, y + 8, w, h, 16); g.fillStyle = 'rgba(28,28,28,0.16)'; g.fill();
    rr(g, bx, y, w, h, 16); fs(g, o.color || '#BFE3EA', 4);
    g.save(); rr(g, bx, y, w, h, 16); g.clip(); const seed = FILM.hashStr(id) % 997; g.fillStyle = o.ink || TEAL_D;
    for (let i = 0, px = bx + 16; px < bx + w - 14; i++, px += 11) { const a = 0.18 + 0.82 * Math.pow(FILM.noise1(i * 0.37, seed), 1.6) * (0.5 + 0.5 * FILM.noise1(i * 0.09, seed + 5)); const bh = Math.max(5, a * (h - 22)); rr(g, px, y + (h - bh) / 2, 6, bh, 3); g.fill(); }
    g.restore();
    if (o.label !== false) text(g, o.durText || dur.toFixed(3) + ' s', bx + w + 26, y + h / 2 + 2, { px: 48, weight: 900, color: o.labelColor || INK });
    return { bx, w, h };
  };

  // ------------------------------------------------------------ the two ways
  // a grey placeholder: a picture belongs here and is not shown
  MKF.hatch = function (g, x, y, w, h, o) {
    o = o || {}; const r = o.r == null ? 10 : o.r; g.save(); rr(g, x, y, w, h, r); g.clip(); g.fillStyle = o.fill || '#9AA0AA'; g.fillRect(x, y, w, h);
    g.strokeStyle = o.stripe || 'rgba(255,255,255,0.18)'; g.lineWidth = o.lw || 16; const st = o.step || 52; g.beginPath(); for (let d = -h; d < w + st; d += st) { g.moveTo(x + d + (o.shift || 0) % st, y + h); g.lineTo(x + d + h + (o.shift || 0) % st, y); } g.stroke(); g.restore();
    rr(g, x, y, w, h, r); fs(g, null, o.ink == null ? 4 : o.ink);
  };
  // viewfinder corners round a rect, a red record dot (o.rec 0..1) and a small centre cross
  MKF.brackets = function (g, x, y, w, h, o) {
    o = o || {}; const L = o.len || 64, col = o.color || '#FFFFFF';
    for (const [lw, c] of [[o.lw ? o.lw + 6 : 15, INK], [o.lw || 8, col]]) {
      g.beginPath();
      for (const [cx, cy, dx, dy] of [[x, y, 1, 1], [x + w, y, -1, 1], [x + w, y + h, -1, -1], [x, y + h, 1, -1]]) { g.moveTo(cx + dx * L, cy); g.lineTo(cx, cy); g.lineTo(cx, cy + dy * L); }
      if (o.cross !== false) { g.moveTo(x + w / 2 - 22, y + h / 2); g.lineTo(x + w / 2 + 22, y + h / 2); g.moveTo(x + w / 2, y + h / 2 - 22); g.lineTo(x + w / 2, y + h / 2 + 22); }
      g.lineWidth = lw; g.strokeStyle = c; g.lineCap = 'round'; g.lineJoin = 'round'; g.stroke();
    }
    if (o.rec != null) { g.beginPath(); g.arc(x + 46, y + 46, 16, 0, 7); fs(g, o.rec > 0.5 ? RED : '#7A2A25', 4); }
  };
  // a small game window: a title bar and a game drawn in the kit's style (MKF.gameScene; never the game's real picture)
  MKF.gameWindow = function (g, x, y, w, h, o) {
    o = o || {}; rr(g, x + 8, y + 10, w, h, 14); g.fillStyle = 'rgba(0,0,0,0.25)'; g.fill();
    rr(g, x, y, w, h, 14); fs(g, '#4A4F59', 4.6);
    ['#E5675C', '#EDB549', '#6CC072'].forEach((cc, i) => { g.beginPath(); g.arc(x + 28 + i * 30, y + 24, 9, 0, 7); g.fillStyle = cc; g.fill(); });
    MKF.gameScene(g, x + 12, y + 46, w - 24, h - 58, { pan: o.shift, t: o.t });
    rr(g, x + 12, y + 46, w - 24, h - 58, 6); fs(g, null, 3);
  };
  // A game, running, drawn in the kit's flat style: a dusk sky with a low sun and drifting clouds, far hills, a castle on its
  // own hill, near hills with pines, and the game's HUD (a health bar, a round minimap). It stands for "a game" in general:
  // the Crownfall village's own picture is private and is never shown or re-created. Clipped to (x, y, w, h).
  //   o.pan  how far the in-game camera has travelled (px at this size): the hills slide at their depths
  //   o.t    the clouds' drift; o.hud false hides the HUD (tiny thumbnails); o.map false hides only the minimap; o.r corner;
  //   o.pad  the HUD's inset from the edges, as a fraction of h (0.06); o.zoom the in-game camera closing in on the castle
  //          (the world grows, the HUD stays put)
  MKF.gameScene = function (g, x, y, w, h, o) {
    o = o || {}; const t = o.t || 0, pan = o.pan || 0, z = o.zoom || 1, lw = Math.max(1.4, h / 190) / z;
    const ridge = (base, amp, f, ph, par, col, top) => {          // a line of hills at one depth
      g.beginPath(); g.moveTo(x - 4, y + h + 4);
      for (let i = 0; i <= 48; i++) { const u = i / 48, s = (u * w + pan * par) / w; g.lineTo(x + u * w, y + h * (base - amp * (0.62 * Math.sin(s * f + ph) + 0.38 * Math.sin(s * f * 2.3 + ph * 1.7)))); }
      g.lineTo(x + w + 4, y + h + 4); g.closePath(); g.fillStyle = col; g.fill(); if (top) { g.lineWidth = lw; g.strokeStyle = INK; g.lineJoin = 'round'; g.stroke(); }
    };
    g.save(); rr(g, x, y, w, h, o.r == null ? 6 : o.r); g.clip();
    const sky = g.createLinearGradient(0, y, 0, y + h * 0.72); sky.addColorStop(0, '#2F3E6E'); sky.addColorStop(0.55, '#7E6CA8'); sky.addColorStop(1, '#F4AE6E');
    g.fillStyle = sky; g.fillRect(x, y, w, h);
    g.save(); if (z !== 1) { const zx = x + w * 0.42, zy = y + h * 0.62; g.translate(zx, zy); g.scale(z, z); g.translate(-zx, -zy); }
    g.beginPath(); g.arc(x + w * 0.72 - pan * 0.04, y + h * 0.5, h * 0.1, 0, 7); g.fillStyle = '#FFE6A8'; g.fill();          // the low sun
    for (const [u, v, s, sp] of [[0.18, 0.2, 1, 9], [0.6, 0.12, 0.8, 6], [0.95, 0.3, 0.65, 11]]) {                                // clouds
      const cx = x + (((u * w - pan * 0.15 + t * sp * w / 900) % (w * 1.3)) + w * 1.3) % (w * 1.3) - w * 0.15, cy = y + v * h, r = h * 0.045 * s;
      g.beginPath(); g.arc(cx - r * 1.2, cy + r * 0.25, r * 0.85, 0, 7); g.arc(cx, cy - r * 0.1, r * 1.15, 0, 7); g.arc(cx + r * 1.3, cy + r * 0.3, r * 0.8, 0, 7);
      g.rect(cx - r * 1.9, cy + r * 0.2, r * 3.9, r * 0.9); g.fillStyle = 'rgba(250,236,240,0.92)'; g.fill();
    }
    ridge(0.66, 0.06, 5.2, 0.4, 0.25, '#8A78B4', false);                                                                       // far hills
    // the castle's hill and the castle (dark, a few lit windows), which slide with the middle depth
    const kx = x + w * 0.4 - pan * 0.55, ky = y + h * 0.6, kw = w * 0.11, kh = h * 0.13;
    g.beginPath(); g.ellipse(kx, y + h * 0.98, w * 0.31, h * 0.38, 0, Math.PI, 0); g.fillStyle = '#5E8F6B'; g.fill(); g.lineWidth = lw; g.strokeStyle = INK; g.stroke();
    const CS = '#2C2B45';
    g.beginPath(); g.rect(kx - kw / 2, ky - kh, kw, kh);                                                                        // the keep
    for (let i = 0; i < 5; i++) g.rect(kx - kw / 2 + i * kw / 4.5, ky - kh - kh * 0.14, kw / 9, kh * 0.15);                 // its battlements
    for (const sx of [-1, 1]) { const tx = kx + sx * kw * 0.62, tw = kw * 0.3, th = kh * 1.45; g.rect(tx - tw / 2, ky - th, tw, th);
      g.moveTo(tx - tw * 0.68, ky - th); g.lineTo(tx, ky - th - kh * 0.55); g.lineTo(tx + tw * 0.68, ky - th); g.closePath(); }   // two towers, pointed roofs
    g.fillStyle = CS; g.fill(); g.lineWidth = lw; g.strokeStyle = INK; g.lineJoin = 'round'; g.stroke();
    const fx = kx + kw * 0.62, fy = ky - kh * 1.45 - kh * 0.55; line(g, fx, fy, fx, fy - kh * 0.35, Math.max(1.2, lw * 0.8), INK);   // a pennant
    g.beginPath(); g.moveTo(fx, fy - kh * 0.35); g.lineTo(fx + kw * 0.32 * (1 + 0.08 * Math.sin(t * 5)), fy - kh * 0.27); g.lineTo(fx, fy - kh * 0.19); g.closePath(); g.fillStyle = VIOLET; g.fill();
    g.fillStyle = '#FFD27A'; for (const [u, v] of [[-0.22, 0.45], [0.18, 0.45], [-0.02, 0.72], [-0.62, 0.9], [0.62, 0.9]]) g.fillRect(kx + u * kw - kw * 0.04, ky - kh * v, kw * 0.08, kh * 0.13);
    ridge(0.86, 0.05, 3.6, 2.1, 1.0, '#3F7656', true);                                                                         // near hills
    g.fillStyle = '#2B5A42';                                                                                                    // pines on them
    for (let i = -2; i < 14; i++) { const px = x + ((i * w * 0.093 - pan) % (w * 1.4) + w * 1.4) % (w * 1.4) - w * 0.2, s = (u => 0.86 - 0.05 * (0.62 * Math.sin(u * 3.6 + 2.1) + 0.38 * Math.sin(u * 3.6 * 2.3 + 2.1 * 1.7)))((px - x + pan) / w), py = y + h * s + h * 0.02, ph = h * (0.07 + 0.03 * ((i * 7 + 3) % 4) / 3);
      if (i % 3 === 1) continue; g.beginPath(); g.moveTo(px, py - ph); g.lineTo(px + ph * 0.36, py); g.lineTo(px - ph * 0.36, py); g.closePath(); g.fill(); g.lineWidth = Math.max(1, lw * 0.7); g.strokeStyle = INK; g.stroke(); }
    g.restore();
    if (o.hud !== false) {
      const lw = Math.max(1.4, h / 190), pad = h * (o.pad || 0.06), hr = h * 0.032, bw = w * 0.24, bh = h * 0.05, hx = x + pad, hy = y + h - pad - bh;      // the health bar, bottom left
      g.save(); g.translate(hx + hr, hy + bh / 2); g.beginPath(); g.moveTo(0, hr * 0.9); g.bezierCurveTo(-hr * 1.6, -hr * 0.1, -hr * 0.7, -hr * 1.3, 0, -hr * 0.45);
      g.bezierCurveTo(hr * 0.7, -hr * 1.3, hr * 1.6, -hr * 0.1, 0, hr * 0.9); g.fillStyle = '#E5484D'; g.fill(); g.lineWidth = lw; g.strokeStyle = INK; g.stroke(); g.restore();
      const bx = hx + hr * 2.8; rr(g, bx, hy, bw, bh, bh / 2); g.fillStyle = 'rgba(30,26,34,0.75)'; g.fill();
      rr(g, bx + bh * 0.16, hy + bh * 0.16, (bw - bh * 0.32) * 0.72, bh * 0.68, bh * 0.34); g.fillStyle = '#E5484D'; g.fill();
      rr(g, bx, hy, bw, bh, bh / 2); g.lineWidth = lw; g.strokeStyle = INK; g.stroke();
      if (o.map !== false) { const mr = h * 0.085, mx = x + mr + pad, my = y + mr + pad;                                        // the minimap, top left
        g.beginPath(); g.arc(mx, my, mr, 0, 7); g.fillStyle = 'rgba(233,223,198,0.88)'; g.fill(); g.lineWidth = lw; g.strokeStyle = INK; g.stroke();
        g.fillStyle = '#5E8F6B'; g.beginPath(); g.arc(mx - mr * 0.35, my + mr * 0.2, mr * 0.32, 0, 7); g.fill();
        g.save(); g.translate(mx, my); g.rotate(0.6 + 0.2 * Math.sin(t * 0.7)); g.beginPath(); g.moveTo(0, -mr * 0.38); g.lineTo(mr * 0.22, mr * 0.26); g.lineTo(-mr * 0.22, mr * 0.26); g.closePath(); g.fillStyle = RED; g.fill(); g.restore(); }
    }
    g.restore();
  };
  // a small film camera, side on, its lens to the right (o.face -1: to the left); (x, y) the body's centre. o.rec 0..1 lights
  // its record dot. Returns the socket on its back, where a cable starts.
  MKF.movieCam = function (g, x, y, s, o) {
    o = o || {}; const f = o.face === -1 ? -1 : 1; g.save(); g.translate(x, y); g.scale(s * f, s);
    for (const [rx, R] of [[-36, 36], [36, 31]]) { g.beginPath(); g.arc(rx, -70, R, 0, 7); fs(g, '#4A4F59', 4.6); g.beginPath(); g.arc(rx, -70, R * 0.3, 0, 7); fs(g, '#C9CED6', 3);
      for (let k = 0; k < 3; k++) { const a = k * 2.094 + 0.4; g.beginPath(); g.arc(rx + Math.cos(a) * R * 0.62, -70 + Math.sin(a) * R * 0.62, R * 0.15, 0, 7); g.fillStyle = '#2E323A'; g.fill(); } }
    rr(g, -80 + 8, -38 + 10, 156, 96, 16); g.fillStyle = 'rgba(0,0,0,0.25)'; g.fill();
    rr(g, -80, -38, 156, 96, 16); fs(g, '#3D414A', 4.6);
    poly(g, [76, -12, 128, -40, 128, 52, 76, 26]); fs(g, '#5B6472', 4.6);
    g.beginPath(); g.arc(-50, -10, 11, 0, 7); fs(g, (o.rec || 0) > 0.5 ? RED : '#7A2A25', 3.4);
    g.restore(); return [x - f * 80 * s, y + 14 * s];
  };
  // a steel hook hanging from (x, y) (the end of a cable), s 1 = about 70 px tall; o.rot swings it
  MKF.hook = function (g, x, y, s, o) {
    o = o || {}; g.save(); g.translate(x, y); g.rotate(o.rot || 0); g.scale(s, s);
    const path = () => { g.beginPath(); g.moveTo(0, -4); g.lineTo(0, 34); g.arc(-16, 34, 16, 0, Math.PI, false); g.lineTo(-32, 22); };
    for (const [lw, col] of [[16, INK], [8, '#D6DCE4']]) { path(); g.lineWidth = lw; g.strokeStyle = col; g.lineCap = 'round'; g.lineJoin = 'round'; g.stroke(); }
    poly(g, [-32, 10, -42, 26, -26, 24]); fs(g, '#D6DCE4', 3.4);                                                               // its barb
    rr(g, -9, -18, 18, 18, 4); fs(g, '#8A909C', 3.4);                                                                          // the eye where the cable joins
    g.restore();
  };
  // a pen nib, its point at (x, y), pointing down-left by rot
  MKF.nib = function (g, x, y, s, rot) {
    g.save(); g.translate(x, y); g.rotate(rot == null ? 0.6 : rot); g.scale(s, s);
    rr(g, -26, -330, 52, 190, 20); fs(g, '#3D414A', 4.6); rr(g, -30, -160, 60, 40, 8); fs(g, GOLD, 4);     // the holder and its collar
    g.beginPath(); g.moveTo(0, 0); g.bezierCurveTo(-10, -40, -44, -70, -34, -124); g.lineTo(34, -124); g.bezierCurveTo(44, -70, 10, -40, 0, 0); g.closePath(); fs(g, '#E9EDF2', 4.6);
    line(g, 0, -6, 0, -66, 3.4, INK); g.beginPath(); g.arc(0, -74, 8, 0, 7); fs(g, INK);
    g.restore();
  };
  // an ink stroke: a calligraphic wave from (x, y), w wide, drawn to k; returns the pen's place
  MKF.inkStroke = function (g, x, y, w, amp, k, o) {
    o = o || {}; const N = 80, n = Math.max(1, Math.round(N * clamp(k, 0, 1))), P = u => [x + u * w, y + Math.sin(u * Math.PI * 2.2) * amp * (1 - 0.3 * u)];
    g.beginPath(); for (let i = 0; i <= n; i++) { const [px, py] = P(i / N), th = (o.lw || 13) * (0.35 + 0.65 * Math.abs(Math.sin(i / N * Math.PI * 2.2 + 0.9))); g.lineTo(px, py - th / 2); }
    for (let i = n; i >= 0; i--) { const [px, py] = P(i / N), th = (o.lw || 13) * (0.35 + 0.65 * Math.abs(Math.sin(i / N * Math.PI * 2.2 + 0.9))); g.lineTo(px, py + th / 2); }
    g.closePath(); g.fillStyle = o.color || INK; g.fill(); return P(n / N);
  };

  // ------------------------------------------------------------ the trailer's slate
  // A film slate: clapper sticks over a board with an empty screen. (x, y) top-left of the board; o.clap (0..1: the stick
  // raised), o.fields [left, right] written on the bottom strip. Returns the screen's rect.
  MKF.slate = function (g, x, y, w, h, o) {
    o = o || {}; const sh = 74, m = 34, fh = o.fields ? 104 : m;
    const sticks = (yy, rot) => { g.save(); g.translate(x, yy + sh); g.rotate(rot); g.translate(-x, -(yy + sh)); rr(g, x, yy, w, sh, 10); fs(g, '#F3F1EA', 4.6);
      g.save(); rr(g, x, yy, w, sh, 10); g.clip(); g.fillStyle = SLATE; for (let sx = x - sh; sx < x + w; sx += 132) { g.beginPath(); g.moveTo(sx, yy + sh); g.lineTo(sx + 66, yy + sh); g.lineTo(sx + 66 + sh, yy); g.lineTo(sx + sh, yy); g.closePath(); g.fill(); } g.restore();
      rr(g, x, yy, w, sh, 10); fs(g, null, 4.6); g.restore(); };
    rr(g, x + 12, y + 14, w, h, 18); g.fillStyle = 'rgba(28,28,28,0.2)'; g.fill();
    sticks(y - sh - 6, -0.26 * clamp(o.clap == null ? 1 : o.clap, 0, 1)); sticks(y - 4, 0);
    rr(g, x, y + sh - 10, w, h - sh + 10, 18); fs(g, SLATE, 4.6);
    const r = { x: x + m, y: y + sh + m - 10, w: w - 2 * m, h: h - sh - m - fh + 10 };
    if (o.fields) { const fy = r.y + r.h + (fh + 0) / 2 + 2; line(g, x + m, r.y + r.h + 16, x + w - m, r.y + r.h + 16, 3, 'rgba(255,255,255,0.35)');
      text(g, o.fields[0], x + m + 8, fy + 8, { px: 54, weight: 900, color: '#F3F1EA' }); text(g, o.fields[1], x + w - m - 8, fy + 8, { px: 60, weight: 900, color: GOLD, align: 'right' }); }
    return r;
  };
  // an empty screen: a dashed outline on the slate's dark board
  MKF.emptyScreen = function (g, r, o) { o = o || {}; g.save(); g.setLineDash([22, 16]); rr(g, r.x, r.y, r.w, r.h, 10); g.lineWidth = 5; g.strokeStyle = o.color || 'rgba(255,255,255,0.55)'; g.stroke(); g.restore(); };
  // A stills trailer that is not shown: blank frames (the film's "not shown" look, C07's pale stills) drift in slow zooms and
  // crossfade, one every o.every s over o.fade s, under a frosted pane with C07's padlock (o.lock 0..1 the padlock shut; o.ls
  // its scale). The shape of the trailer, none of its pictures.
  MKF.blankCards = function (g, r, t, o) {
    o = o || {}; const every = o.every || 1.5, fade = o.fade || 0.6, T0 = o.t0 || 0, PALE = ['#C7CCD3', '#AEB5BE', '#D5D9DE', '#BCC2CA'];
    g.save(); rr(g, r.x, r.y, r.w, r.h, 8); g.clip(); g.fillStyle = '#D9DDE2'; g.fillRect(r.x, r.y, r.w, r.h);
    if (t >= T0) {
      const i = Math.floor((t - T0) / every), u = (t - T0) / every - i;
      const card = (j, a) => { if (a <= 0 || j < 0) return; const lt = (t - T0) - j * every, z = 1.03 + 0.05 * lt / (every + fade), dx = (j % 2 ? -1 : 1) * 14 * lt, dy = (j % 3 - 1) * 8 * lt;
        g.save(); g.globalAlpha *= a; g.translate(r.x + r.w / 2 + dx, r.y + r.h / 2 + dy); g.scale(z, z);
        g.fillStyle = PALE[j % PALE.length]; g.fillRect(-r.w / 2 - 60, -r.h / 2 - 60, r.w + 120, r.h + 120);
        rr(g, -r.w * 0.36, -r.h * 0.34, r.w * 0.72, r.h * 0.68, 10); g.fillStyle = PALE[(j + 2) % PALE.length]; g.fill(); g.lineWidth = 2.6; g.strokeStyle = 'rgba(28,28,28,0.35)'; g.stroke();   // a blank frame
        g.restore(); };
      card(i - 1, 1); card(i, clamp(u * every / fade, 0, 1));
    }
    g.fillStyle = 'rgba(255,255,255,0.34)'; g.fillRect(r.x, r.y, r.w, r.h);                                                    // the frosted pane
    g.restore(); rr(g, r.x, r.y, r.w, r.h, 8); fs(g, null, 4);
    const lk = o.lock == null ? 1 : clamp(o.lock, 0, 1);
    if (lk > 0 && window.MKB && MKB.padlock) MKB.padlock(g, r.x + r.w / 2, r.y + r.h / 2 - (o.ls || 1) * 10, (o.ls || 1) * (0.7 + 0.3 * lk), lk, clamp(lk * 3, 0, 1));
  };
  // a clock face, hands turning with o.a (turns of the long hand); o.fast draws speed marks
  MKF.clockFace = function (g, x, y, r, o) {
    o = o || {}; g.beginPath(); g.arc(x + 10, y + 12, r, 0, 7); g.fillStyle = 'rgba(28,28,28,0.2)'; g.fill();
    g.beginPath(); g.arc(x, y, r, 0, 7); fs(g, PAPER, 6); g.beginPath(); g.arc(x, y, r * 0.86, 0, 7); g.lineWidth = 3; g.strokeStyle = 'rgba(28,28,28,0.2)'; g.stroke();
    for (let i = 0; i < 12; i++) { const an = i * Math.PI / 6; line(g, x + Math.sin(an) * r * 0.74, y - Math.cos(an) * r * 0.74, x + Math.sin(an) * r * 0.86, y - Math.cos(an) * r * 0.86, i % 3 ? 4 : 8, INK); }
    const a = (o.a || 0) * Math.PI * 2, h = a / 12;
    if (o.fast) { g.save(); g.globalAlpha *= 0.3; g.beginPath(); g.moveTo(x, y); g.arc(x, y, r * 0.68, a - Math.PI / 2 - 0.9 * o.fast, a - Math.PI / 2); g.closePath(); g.fillStyle = ORANGE; g.fill(); g.restore(); }
    line(g, x, y, x + Math.sin(h) * r * 0.42, y - Math.cos(h) * r * 0.42, 14, INK); line(g, x, y, x + Math.sin(a) * r * 0.68, y - Math.cos(a) * r * 0.68, 9, o.color || RED);
    g.beginPath(); g.arc(x, y, r * 0.08, 0, 7); fs(g, INK);
  };

  // ------------------------------------------------------------ boxes, threads, small props
  // a labelled box (a step in a loop): o.lit 0..1, o.mono, o.color
  MKF.box = function (g, x, y, w, h, label, o) {
    o = o || {}; const lit = clamp(o.lit || 0, 0, 1);
    rr(g, x + 8, y + 10, w, h, 20); g.fillStyle = 'rgba(28,28,28,0.18)'; g.fill();
    rr(g, x, y, w, h, 20); fs(g, lit > 0 ? (o.litColor || '#FFE3B8') : (o.fill || PAPER), 4.6);
    if (lit > 0) { rr(g, x, y, w, h, 20); g.lineWidth = 4.6 + 5 * lit; g.strokeStyle = o.color || ORANGE; g.stroke(); }
    text(g, label, x + w / 2, y + h / 2 + 2, { px: o.px || 48, weight: 900, mono: o.mono, align: 'center', color: o.ink || INK, maxW: w - 30 });
  };
  // a thread through points (a smooth curve), drawn to k (0..1), a knot at its start and, once whole, at its end
  MKF.thread = function (g, pts, k, o) {
    o = o || {}; k = clamp(k, 0, 1); if (k <= 0 || pts.length < 2) return;
    const P = [pts[0], ...pts, pts[pts.length - 1]], S = [], N = 22;
    for (let i = 1; i < P.length - 2; i++) for (let j = 0; j < N; j++) { const u = j / N, u2 = u * u, u3 = u2 * u, q = d => 0.5 * ((2 * P[i][d]) + (-P[i - 1][d] + P[i + 1][d]) * u + (2 * P[i - 1][d] - 5 * P[i][d] + 4 * P[i + 1][d] - P[i + 2][d]) * u2 + (-P[i - 1][d] + 3 * P[i][d] - 3 * P[i + 1][d] + P[i + 2][d]) * u3); S.push([q(0), q(1)]); }
    S.push(pts[pts.length - 1]); const n = Math.max(2, Math.ceil(S.length * k));
    for (const [lw, col] of [[o.lw ? o.lw + 6 : 13, INK], [o.lw || 7, o.color || RED]]) { g.beginPath(); for (let i = 0; i < n; i++) g.lineTo(S[i][0], S[i][1]); g.lineWidth = lw; g.strokeStyle = col; g.lineCap = 'round'; g.lineJoin = 'round'; g.stroke(); }
    g.beginPath(); g.arc(pts[0][0], pts[0][1], o.knot || 12, 0, 7); fs(g, o.color || RED, 4);
    if (k >= 1) { const e = pts[pts.length - 1]; g.beginPath(); g.arc(e[0], e[1], o.knot || 12, 0, 7); fs(g, o.color || RED, 4); }
    return S[n - 1];
  };
  // a note card carrying a strip of film that runs (frames sliding, a dot moving frame by frame): "moving footage", drawn
  MKF.filmNote = function (g, x, y, s, t, o) {
    o = o || {}; g.save(); g.translate(x, y); g.rotate(o.rot || 0); g.scale(s, s);
    rr(g, -230 + 10, -150 + 12, 460, 300, 14); g.fillStyle = 'rgba(28,28,28,0.2)'; g.fill(); rr(g, -230, -150, 460, 300, 14); fs(g, '#FFF1B8', 4.6);
    g.save(); rr(g, -206, -96, 412, 192, 8); g.clip(); g.fillStyle = '#23272F'; g.fillRect(-206, -96, 412, 192);
    const sh = (t * 150) % 138;
    for (let i = -1; i < 5; i++) { const fx = -206 + i * 138 - sh + 14; rr(g, fx, -62, 118, 124, 8); g.fillStyle = '#F3F1EA'; g.fill();
      const ph = (((Math.floor(t * 150 / 138) + i) % 4) + 4) % 4; g.beginPath(); g.arc(fx + 24 + ph * 23, 18 - Math.abs(Math.sin(ph * 0.9)) * 44, 15, 0, 7); g.fillStyle = ORANGE; g.fill(); g.lineWidth = 3; g.strokeStyle = INK; g.stroke();
      g.fillStyle = '#9AA0AA'; g.fillRect(fx + 6, 44, 106, 5);
      for (let k = 0; k < 4; k++) { g.fillStyle = '#F3F1EA'; rr(g, fx + 8 + k * 30, -88, 16, 16, 4); g.fill(); rr(g, fx + 8 + k * 30, 72, 16, 16, 4); g.fill(); } }
    g.restore(); rr(g, -206, -96, 412, 192, 8); fs(g, null, 4);
    g.restore();
  };
  // the author's verdict on the effects, as a note from the author's chair: two pictograms, no words. Left: a crowd of small
  // waveforms with a red minus (fewer); right: a speaker with a red arrow down (quieter). o.lit1, o.lit2 (0..1) light each half
  MKF.verdictNote = function (g, x, y, s, o) {
    o = o || {}; g.save(); g.translate(x, y); g.rotate(o.rot || 0); g.scale(s, s);
    rr(g, -230 + 10, -130 + 12, 460, 260, 14); g.fillStyle = 'rgba(28,28,28,0.2)'; g.fill(); rr(g, -230, -130, 460, 260, 14); fs(g, '#FFF1B8', 4.6);
    line(g, 0, -100, 0, 100, 3, 'rgba(28,28,28,0.25)');
    const hi = (cx, k) => { if (k > 0) { g.save(); g.globalAlpha *= k; rr(g, cx - 104, -112, 208, 224, 14); g.fillStyle = 'rgba(217,68,59,0.18)'; g.fill(); g.restore(); } };
    hi(-115, clamp(o.lit1 || 0, 0, 1)); hi(115, clamp(o.lit2 || 0, 0, 1));
    // many: seven little coloured bursts, overlapping
    const COL = ['#E46F5E', '#4E8FCF', '#3E9C72', '#E89A3A', '#8C6BC2', '#D0577F', '#4E8FCF'];
    for (let i = 0; i < 7; i++) { const bx = -190 + i * 18, by = -30 + (i % 3) * 16; g.strokeStyle = COL[i]; g.lineWidth = 5; g.lineCap = 'round'; g.beginPath();
      for (let k = 0; k < 9; k++) { const hh = (8 + 26 * Math.abs(Math.sin(i * 1.7 + k * 1.3))) * (1 - Math.abs(k - 4) / 6); g.moveTo(bx + k * 8, by - hh); g.lineTo(bx + k * 8, by + hh); } g.stroke(); }
    for (const [lw, col] of [[20, INK], [11, RED]]) { g.beginPath(); g.moveTo(-160, 70); g.lineTo(-70, 70); g.lineWidth = lw; g.strokeStyle = col; g.lineCap = 'round'; g.stroke(); }
    // loud: a speaker with waves, and a red arrow down
    MKD.speaker(g, 80, -10, 0.82, { color: INK, waves: 3 });
    MKD.arrow(g, 190, -70, 190, 80, { color: RED, lw: 12, head: 34 });
    g.restore();
  };
  // a file's name on a card with a file icon (a file a tool wrote)
  MKF.file = function (g, x, y, name, o) {
    o = o || {}; const px = o.px || 44; g.save(); g.font = '700 ' + px + 'px ' + MKD.MONO; const w = g.measureText(name).width + 110, h = px * 1.9; g.restore();
    rr(g, x + 7, y + 9, w, h, 14); g.fillStyle = 'rgba(28,28,28,0.18)'; g.fill(); rr(g, x, y, w, h, 14); fs(g, o.fill || PAPER, 4);
    MKA.fileIcon(g, x + 42, y + h / 2, 'file'); text(g, name, x + 78, y + h / 2 + 2, { px, weight: 700, mono: true, color: '#2D3340' }); return { w, h };
  };
  // a small camera (a screenshot); o.cross strikes it
  MKF.camIcon = function (g, x, y, s, o) {
    o = o || {}; g.save(); g.translate(x, y); g.scale(s, s); rr(g, -22, -52, 44, 26, 6); fs(g, '#5B6472', 4); rr(g, -62, -36, 124, 84, 14); fs(g, '#7D8590', 4.6);
    g.beginPath(); g.arc(0, 6, 28, 0, 7); fs(g, '#DDE7EE', 4.6); g.beginPath(); g.arc(0, 6, 12, 0, 7); fs(g, SLATE); g.restore();
    if (o.cross) MKD.cross(g, x, y + 4 * s, 44 * s * clamp(o.cross, 0, 1));
  };
  // a keyboard, struck through (o.cross 0..1): nothing is typed by hand
  MKF.keyboard = function (g, x, y, s, o) {
    o = o || {}; g.save(); g.translate(x, y); g.scale(s, s); rr(g, -150 + 8, -60 + 10, 300, 120, 16); g.fillStyle = 'rgba(28,28,28,0.18)'; g.fill(); rr(g, -150, -60, 300, 120, 16); fs(g, '#C9CED6', 4.6);
    for (let r = 0; r < 3; r++) for (let k = 0; k < 8 - (r === 2 ? 2 : 0); k++) { if (r === 2 && k === 2) { rr(g, -132 + k * 34, -44 + r * 34, 124, 26, 6); fs(g, PAPER, 2.6); k += 3; continue; } rr(g, -132 + k * 34 + (r === 2 ? 0 : r * 8), -44 + r * 34, 26, 26, 6); fs(g, PAPER, 2.6); }
    g.restore(); if (o.cross > 0) { const k = clamp(o.cross, 0, 1); for (const [lw, col] of [[22 * s, INK], [12 * s, RED]]) { g.beginPath(); g.moveTo(x - 170 * s, y + 80 * s); g.lineTo(x - 170 * s + 340 * s * k, y + 80 * s - 160 * s * k); g.lineWidth = lw; g.strokeStyle = col; g.lineCap = 'round'; g.stroke(); } }
  };
  // a browser with no window: only a dashed ghost of the frame, and inside it the canvas, which is real
  MKF.ghost = function (g, x, y, w, h, o) {
    o = o || {}; g.save(); g.setLineDash([20, 14]); g.lineDashOffset = -(o.t || 0) * 20; rr(g, x, y, w, h, 18); g.lineWidth = 5; g.strokeStyle = 'rgba(28,28,28,0.55)'; g.stroke(); line(g, x, y + 58, x + w, y + 58, 4, 'rgba(28,28,28,0.45)');
    for (let i = 0; i < 3; i++) { g.beginPath(); g.arc(x + 36 + i * 34, y + 30, 10, 0, 7); g.lineWidth = 4; g.stroke(); }
    g.restore(); const r = { x: x + 24, y: y + 78, w: w - 48, h: h - 102 };
    g.save(); rr(g, r.x, r.y, r.w, r.h, 6); g.clip(); g.fillStyle = '#14161A'; g.fillRect(r.x, r.y, r.w, r.h); if (o.content) o.content(g, r); g.restore(); rr(g, r.x, r.y, r.w, r.h, 6); fs(g, null, 4); return r;
  };
  // a real still in a plain frame (cream by default), o.zoom a slow push inside it, o.a alpha, o.label a chip under it
  MKF.pic = function (g, name, x, y, w, h, o) {
    o = o || {}; const b = o.b == null ? 12 : o.b; g.save(); if (o.a != null) g.globalAlpha *= o.a;
    if (o.rot) { g.translate(x + w / 2, y + h / 2); g.rotate(o.rot); g.translate(-x - w / 2, -y - h / 2); }
    rr(g, x - b + 10, y - b + 12, w + 2 * b, h + 2 * b, 8); g.fillStyle = 'rgba(28,28,28,0.22)'; g.fill();
    rr(g, x - b, y - b, w + 2 * b, h + 2 * b, 8); fs(g, o.frame || '#F3E3C8', 4.6);
    g.save(); g.beginPath(); g.rect(x, y, w, h); g.clip(); MK.drawImg(g, MK.img[name], x, y, w, h, 'cover', o.zoom || 1); g.restore();
    g.beginPath(); g.rect(x, y, w, h); g.lineWidth = 2.6; g.strokeStyle = INK; g.stroke();
    if (o.label) MK.chip(g, o.label, x + w / 2, y + h + b + 48, { px: o.labelPx || 48, color: o.labelColor || TEAL });
    g.restore();
  };

  // ------------------------------------------------------------ the mix lanes (film time across w px)
  const D = () => MKF.DATA;
  // tools/mix.py: lines closer than 1.4 s share one duck; 0.25 s lead, 0.2 s hold, 0.45 s attack, 1.1 s release
  let DUCKS = null;
  MKF.ducks = function () {
    if (DUCKS) return DUCKS; const out = [];
    for (const l of D().final.lines) { const a = l[1] - 0.25, b = l[2] + 0.2; if (out.length && a - out[out.length - 1][1] < 1.4) out[out.length - 1][1] = Math.max(out[out.length - 1][1], b); else out.push([a, b]); }
    return (DUCKS = out);
  };
  MKF.down = function (t) { let d = 0; for (const [a, b] of MKF.ducks()) { const s = Math.min(clamp((t - (a - 0.45)) / 0.45, 0, 1), 1 - clamp((t - b) / 1.1, 0, 1)); d = Math.max(d, s * s * (3 - 2 * s)); } return d; };
  const laneBg = (g, x, y, w, h, col) => { rr(g, x, y, w, h, 12); fs(g, col || '#FFFDF6', 4); };
  // the voice: every final take as a block; o.n how many are in
  MKF.laneVoice = function (g, x, y, w, h, o) {
    o = o || {}; const pps = w / D().final.total, n = o.n == null ? 99 : o.n; laneBg(g, x, y, w, h);
    D().final.lines.forEach((l, i) => { const a = clamp(n - i, 0, 1); if (a <= 0) return; g.globalAlpha = a; rr(g, x + l[1] * pps, y + 14, Math.max(4, (l[2] - l[1]) * pps - 1), h - 28, 4); fs(g, o.color || TEAL, 2); g.globalAlpha = 1; });
  };
  // the music: two tracks, each a band whose height is its level: full where nobody speaks, down under each spoken stretch
  MKF.laneMusic = function (g, x, y, w, h, o) {
    o = o || {}; const T = D().final.total, pps = w / T, LF = D().LF, k = o.k == null ? 1 : clamp(o.k, 0, 1); laneBg(g, x, y, w, h);
    const lvl = t => 0.3 + 0.7 * (1 - MKF.down(t));          // drawn height of "down 19 dB": the shape, not a scale
    const v1 = t => (0.45 + 0.55 * clamp((t - 6) / 3, 0, 1)) * (1 - clamp((t - (LF + 3)) / 10, 0, 1)), v2 = t => clamp((t - LF) / 5, 0, 1);
    const band = (vol, t0, t1, col) => { const te = Math.min(t1, T * k); if (te <= t0) return; const pts = []; for (let t = t0; t <= te; t += 0.4) pts.push([x + t * pps, lvl(t) * vol(t) * (h / 2 - 12)]); if (!pts.length) return;
      g.beginPath(); pts.forEach(p => g.lineTo(p[0], y + h / 2 - p[1])); for (let i = pts.length - 1; i >= 0; i--) g.lineTo(pts[i][0], y + h / 2 + pts[i][1]); g.closePath(); fs(g, col, 3); };
    g.save(); rr(g, x, y, w, h, 12); g.clip(); band(v1, 0, LF + 13, o.c1 || '#C9A7E8'); band(v2, LF, T, o.c2 || VIOLET); g.restore(); rr(g, x, y, w, h, 12); fs(g, null, 4);
  };
  const FXCOL = ['#E46F5E', '#4E8FCF', '#3E9C72', '#E89A3A', '#8C6BC2', '#D0577F'];
  // the eight sounds written in code, at the nine places the mix puts them; o.lit lights them
  MKF.laneCode = function (g, x, y, w, h, o) {
    o = o || {}; const pps = w / D().final.total, a = o.a == null ? 1 : o.a; if (a <= 0) return [];
    const out = []; g.save(); g.globalAlpha *= a;
    D().code9.forEach(([name, t0, dur], i) => { const bw = Math.max(dur * pps, o.minW || 44), bh = (o.amp || 0.5) * h, bx = x + t0 * pps, im = MK.img['f_wf_code_' + name];
      const cv = im && FILM.cache('mkf_code|' + name + '|' + (o.color || TEAL_D), (cg, cvs) => { cg.drawImage(im, 0, 0, cvs.width, cvs.height); cg.globalCompositeOperation = 'source-in'; cg.fillStyle = o.color || TEAL_D; cg.fillRect(0, 0, cvs.width, cvs.height); }, im.width, im.height);
      if (o.lit) { rr(g, bx - 5, y + h / 2 - bh / 2 - 8, bw + 10, bh + 16, 8); g.fillStyle = 'rgba(242,195,122,' + 0.55 * o.lit + ')'; g.fill(); }
      if (cv) g.drawImage(cv, bx, y + h / 2 - bh / 2, bw, bh); else { g.fillStyle = TEAL_D; g.fillRect(bx, y + h / 2 - 3, bw, 6); }
      out.push({ name, x: bx + bw / 2, y: y + h / 2 + bh / 2 }); });
    g.restore(); return out;
  };
  // the thirty-three designed effects at their real places, each as tall as its level against the voice (the dashed lines):
  // o.n how many are in (they drop in one after another), o.fall 0..1 (they fall away), o.hot 0..1 lights the one over the voice
  MKF.lane33 = function (g, x, y, w, h, o) {
    o = o || {}; const pps = w / D().final.total, n = o.n == null ? 99 : o.n, fall = clamp(o.fall || 0, 0, 1), V = o.V || h * 0.3, cy = y + h / 2; let top = null;
    D().sfx33.forEach(([name, level, t0, dur], i) => {
      const a = clamp(n - i, 0, 1); if (a <= 0) return; const amp = V * Math.pow(10, level / 20), bw = Math.max(dur * pps, o.minW || 56), bx = x + t0 * pps, col = level > 0 ? RED : FXCOL[i % FXCOL.length];
      const im = MK.img['f_wf_E' + String(i + 1).padStart(2, '0')]; const cv = im && FILM.cache('mkf_e|' + i + '|' + col, (cg, cvs) => { cg.drawImage(im, 0, 0, cvs.width, cvs.height); cg.globalCompositeOperation = 'source-in'; cg.fillStyle = col; cg.fillRect(0, 0, cvs.width, cvs.height); }, im.width, im.height);
      const f = clamp(fall * 1.6 - (i % 7) * 0.08, 0, 1), fe = f * f, drop = (1 - FILM.ease.outCubic(a)) * -90 + fe * (h + 260);
      g.save(); g.globalAlpha *= a * (1 - fe * 0.8); g.translate(bx + bw / 2, cy + drop); g.rotate(fe * (i % 2 ? 0.9 : -0.9));
      if (cv) g.drawImage(cv, -bw / 2, -amp, bw, amp * 2); else { g.fillStyle = col; g.fillRect(-bw / 2, -amp, bw, amp * 2); }
      g.restore(); if (level > 0) top = { x: bx + bw / 2, y: cy - amp, amp, bw };
    });
    return { V, cy, top };
  };
  window.MKF = MKF;
})();
