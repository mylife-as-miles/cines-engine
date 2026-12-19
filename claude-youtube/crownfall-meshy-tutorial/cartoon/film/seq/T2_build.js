/* T2 · THE BUILD: the rig, the animation library, the export (narration L4 to L6, 47.50 to 87.50 s on the film clock).
   Staged as the making-of does it (film/seq_making_of_examples/G01_game.js): the studio, the teal-hoodie hero presenting, the
   step named on the making-of's chapter card, real clips on the dark-bezel monitor (laid in by tools/inserts.py), drawn
   diagrams beside them, the terminal for the Blender export and a drawn file list of what it writes.
   Clips (1920x1080, 24 fps): ../out/turntables (Meshy renders) and one gameplay upload from the jam trailer.
   Every time is a word anchor; until film/words.js holds this narration, each anchor falls back to the word's place
   estimated inside its line's window (LINES below), so the sequence always lays out in order. */
(function () {
  'use strict';
  const { seg, clamp, lerp } = FILM;
  const C = MKF.C, text = MKD.text, rr = MKD.rr, fs = MKD.fs, slideIn = MKD.slideIn;
  const INK = '#1C1C1C', ORANGE = '#EC9547', TEAL = '#2FA3A0';

  // ---------------------------------------------------------------- anchors (real words first, estimated words second)
  const LINES = [
    [47.50, 59.33, "Step four, the rig. Meshy's auto-rig gave every figure the same twenty-four-bone humanoid skeleton. The hand bones carry the props: sabres, muskets, spears and staffs."],
    [59.33, 74.54, "Step five, the animation library. From Meshy's library we picked clips for each piece: idle, attack, walk and death. A Korvenian pawn draws and fires its musket. A Solforiz rook swings a piston maul."],
    [74.54, 87.50, "Step six, the export. The creator's Blender 5.2 script turns each figure into game files: one rigged figure, one skeleton-only file per clip, and a baked still pose."],
  ];
  const norm = FILM.normWord || (s => String(s).toLowerCase().replace(/[^a-z0-9]/g, ''));
  const EST = [];
  LINES.forEach(([a, b, s]) => { const ws = s.split(/\s+/); const tot = ws.reduce((n, w) => n + w.length + 1, 0); let acc = 0;
    ws.forEach(w => { EST.push({ w, t0: a + 0.15 + (b - a - 0.9) * acc / tot }); acc += w.length + 1; }); });
  const REAL = (FILM.words || []).filter(w => w.t0 > 46.5 && w.t0 < 88.5);
  function find(list, phrase, after) {
    const parts = phrase.split(/\s+/).map(norm).filter(Boolean);
    for (let i = 0; i + parts.length <= list.length; i++) {
      if (list[i].t0 < after - 1e-6) continue; let ok = true;
      for (let j = 0; j < parts.length; j++) if (norm(list[i + j].w) !== parts[j]) { ok = false; break; }
      if (ok) return list[i].t0;
    }
    return null;
  }
  // A(phrase, lo, hi): the phrase's start, searched from lo and kept inside [lo, hi]
  function A(phrase, lo, hi) {
    let t = find(REAL, phrase, lo); if (t == null || t > hi) t = find(EST, phrase, lo); if (t == null) t = lo;
    return clamp(t, lo, hi);
  }
  const L4 = 47.50, L5 = 59.33, L6 = 74.54, END = 87.50;
  const T = {};
  T.rig = A('the rig', L4, L4 + 3); T.auto = A('gave every figure', T.rig, L5 - 6); T.same = A('the same', T.auto, L5 - 5);
  T.skel = A('skeleton', T.same, L5 - 4); T.hand = A('The hand bones', T.skel, L5 - 3);
  T.sabres = A('sabres', T.hand, L5 - 1.6); T.muskets = A('muskets', T.sabres, L5 - 1.2); T.spears = A('spears', T.muskets, L5 - 0.8); T.staffs = A('staffs', T.spears, L5 - 0.3);
  T.lib = A('the animation library', L5, L5 + 3); T.from = A('From Meshys library', T.lib, L6 - 9); T.picked = A('we picked', T.from, L6 - 8);
  T.idle = A('idle', T.picked, L6 - 7); T.attack = A('attack', T.idle, L6 - 6.6); T.walk = A('walk', T.attack, L6 - 6.2); T.death = A('death', T.walk, L6 - 5.8);
  T.korv = A('A Korvenian', T.death, L6 - 4); T.fires = A('fires', T.korv, L6 - 3);
  T.sol = A('A Solforiz', T.fires, L6 - 1.5); T.maul = A('piston maul', T.sol, L6 - 0.3);
  T.exp = A('the export', L6, L6 + 3); T.creator = A('The creators', T.exp, END - 7); T.blender = A('Blender', T.creator, END - 6.5);
  T.turns = A('turns each figure', T.blender, END - 5.5); T.files = A('game files', T.turns, END - 5);
  T.rigged = A('one rigged figure', T.files, END - 4); T.skonly = A('skeleton only', T.rigged, END - 3); T.perclip = A('per clip', T.skonly, END - 2.5);
  T.baked = A('a baked still pose', T.perclip, END - 1.2);

  // ---------------------------------------------------------------- media: stills under the clips, and the clips
  MK.add({ t2_kattack: 'out/media/t2/korvenia-k-attack.jpg', t2_nattack: 'out/media/t2/kwind09-n-attack.jpg', t2_kwire: 'out/media/t2/korvenia-k-wireframe.jpg',
    t2_klineup: 'out/media/t2/korvenia-lineup.jpg', t2_slineup: 'out/media/t2/solforiz-lineup.jpg', t2_wlineup: 'out/media/t2/kwind09-lineup.jpg',
    t2_squeen: 'out/media/t2/solforiz-q-turntable.jpg', t2_game: 'out/media/t2/four-kingdoms.jpg' });
  const TT = 'media/tt/', UP = 'media/gp/';
  MK.addClips({
    t2_kattack_v: { src: TT + 'korvenia-k-attack.mp4' }, t2_nattack_v: { src: TT + 'kwind09-n-attack.mp4' },
    t2_kwire_v: { src: TT + 'korvenia-k-wireframe.mp4' }, t2_klineup_v: { src: TT + 'korvenia-lineup.mp4' },
    t2_slineup_v: { src: TT + 'solforiz-lineup.mp4' }, t2_sturn_v: { src: TT + 'solforiz-k-turntable.mp4' },
    t2_squeen_v: { src: TT + 'solforiz-q-turntable.mp4' }, t2_wlineup_v: { src: TT + 'kwind09-lineup.mp4' },
    t2_game_v: { src: UP + 'four-kingdoms.mp4' },
  });

  // ---------------------------------------------------------------- staging helpers
  const hero = (c, o) => c.fig('hero', Object.assign({ s: 0.6, face: -1, pose: 'stand', expr: 'neutral', dy: -FILM.breath(c.t, 2) }, o));
  // a monitor stand from the screen R down to the studio floor
  function monitorStand(g, R, floorY) {
    const cx = R[0] + R[2] / 2, y0 = R[1] + R[3] + 20;
    MKD.poly(g, [cx - 44, y0, cx + 44, y0, cx + 60, floorY - 14, cx - 60, floorY - 14]); fs(g, '#4A4F59', 3.4);
    rr(g, cx - 170, floorY - 22, 340, 26, 10); fs(g, '#3D414A', 3.4);
  }
  // clips chained on one screen: [name, still, seconds, srcIn]
  function chain(rect, list) { let t = 0; return list.map(([name, , dur, srcIn]) => { const o = { name, rect, srcIn: srcIn || 0, audio: false, loop: true, from: t, to: dur == null ? null : t + dur }; t += dur || 0; return o; }); }
  function stillFor(c, list) { let t = 0; for (const it of list) { if (it[2] == null || c.st < t + it[2]) return it[1]; t += it[2]; } return list[list.length - 1][1]; }
  function screenWithClip(c, list) { const clip = c.shot.clips[0]; MKA.clipStill(c, clip, stillFor(c, list), { bezel: 'monitor' }); }
  // a cream panel with a shadow (the making-of's drawn boards)
  function board(g, x, y, w, h, k, fill) {
    if (k <= 0) return; g.save(); g.globalAlpha *= clamp(k * 2, 0, 1); const dy = (1 - k) * 40;
    rr(g, x + 12, y + 14 + dy, w, h, 22); g.fillStyle = 'rgba(28,28,28,0.2)'; g.fill(); rr(g, x, y + dy, w, h, 22); fs(g, fill || '#FFF3E2', 4.6); g.restore();
  }

  // the auto-rig's humanoid skeleton: 24 bones (spine 6, arms 5 each, legs 4 each); n bones drawn; hands lit
  const J = { hips: [0, 0], sp: [0, -62], sp1: [0, -124], sp2: [0, -186], neck: [0, -232], head: [0, -276], top: [0, -338],
    ls: [-46, -212], la: [-106, -200], lf: [-146, -112], lh: [-172, -30], le: [-182, 4],
    rs: [46, -212], ra: [106, -200], rf: [146, -112], rh: [172, -30], re: [182, 4],
    lu: [-40, 8], ll: [-50, 150], lft: [-56, 282], lt: [-92, 300], ru: [40, 8], rl: [50, 150], rft: [56, 282], rt: [92, 300] };
  const BONES = [['hips', 'sp'], ['sp', 'sp1'], ['sp1', 'sp2'], ['sp2', 'neck'], ['neck', 'head'], ['head', 'top'],
    ['sp2', 'ls'], ['ls', 'la'], ['la', 'lf'], ['lf', 'lh'], ['lh', 'le'], ['sp2', 'rs'], ['rs', 'ra'], ['ra', 'rf'], ['rf', 'rh'], ['rh', 're'],
    ['hips', 'lu'], ['lu', 'll'], ['ll', 'lft'], ['lft', 'lt'], ['hips', 'ru'], ['ru', 'rl'], ['rl', 'rft'], ['rft', 'rt']];
  function skeleton(g, cx, cy, s, n, o) {
    o = o || {}; g.save(); g.translate(cx, cy); g.scale(s, s); g.lineCap = 'round';
    const lit = o.lit || 0, P = k => J[k];
    for (let i = 0; i < Math.min(24, Math.ceil(n)); i++) {
      const [a, b] = BONES[i], k = clamp(n - i, 0, 1), pa = P(a), pb = P(b), ex = lerp(pa[0], pb[0], k), ey = lerp(pa[1], pb[1], k);
      const hand = /^(lh|le|rh|re)$/.test(b) && lit > 0;
      for (const [lw, col] of [[16, INK], [9, hand ? ORANGE : '#F3E3C8']]) { g.beginPath(); g.moveTo(pa[0], pa[1]); g.lineTo(ex, ey); g.lineWidth = lw; g.strokeStyle = col; g.stroke(); }
    }
    const seen = new Set(); for (let i = 0; i < Math.min(24, Math.floor(n)); i++) for (const j of BONES[i]) seen.add(j);
    for (const j of seen) { const p = P(j), hand = /^(lh|rh)$/.test(j) && lit > 0; g.beginPath(); g.arc(p[0], p[1], hand ? 13 + 6 * lit : 10, 0, 7); fs(g, hand ? ORANGE : TEAL, 3.4);
      if (hand && lit > 0) { g.beginPath(); g.arc(p[0], p[1], 26 + 18 * lit, 0, 7); g.lineWidth = 4; g.strokeStyle = 'rgba(236,149,71,' + (0.7 * lit) + ')'; g.stroke(); } }
    g.restore();
  }
  // the four props, drawn (icon centred at 0,0, about 200 px long)
  function propIcon(g, kind, x, y, s, rot) {
    g.save(); g.translate(x, y); g.scale(s, s); g.rotate(rot || 0); g.lineCap = 'round'; g.lineJoin = 'round';
    const stroke = (lw, col, path) => { g.beginPath(); path(); g.lineWidth = lw; g.strokeStyle = col; g.stroke(); };
    if (kind === 'sabre') { const p = () => { g.moveTo(-90, 60); g.quadraticCurveTo(10, 10, 100, -80); }; stroke(18, INK, p); stroke(10, '#DDE3EA', p); stroke(20, INK, () => { g.moveTo(-104, 46); g.lineTo(-74, 78); }); stroke(12, '#C9A24A', () => { g.moveTo(-104, 46); g.lineTo(-74, 78); }); stroke(16, INK, () => { g.moveTo(-96, 66); g.lineTo(-120, 90); }); stroke(8, '#6B4A2E', () => { g.moveTo(-96, 66); g.lineTo(-120, 90); }); }
    if (kind === 'musket') { const p = () => { g.moveTo(-60, 30); g.lineTo(110, -50); }; stroke(16, INK, p); stroke(8, '#6E747E', p); MKD.poly(g, [-120, 62, -50, 22, -30, 42, -100, 86]); fs(g, '#8A5A34', 3.4); }
    if (kind === 'spear') { const p = () => { g.moveTo(-110, 80); g.lineTo(80, -56); }; stroke(16, INK, p); stroke(8, '#9A6B3F', p); MKD.poly(g, [80, -56, 96, -98, 122, -94, 104, -48]); MKD.poly(g, [72, -40, 118, -108, 96, -40]); fs(g, '#DDE3EA', 3.4); }
    if (kind === 'staff') { const p = () => { g.moveTo(-100, 90); g.lineTo(70, -70); }; stroke(16, INK, p); stroke(8, '#7A5532', p); g.beginPath(); g.arc(84, -84, 26, 0, 7); fs(g, '#9FD7F0', 3.4); g.beginPath(); g.arc(78, -92, 8, 0, 7); g.fillStyle = '#FFFFFF'; g.fill(); }
    g.restore();
  }
  // a tile that lands at t0 and lights while `lit`
  function tile(g, t, t0, x, y, w, h, label, lit, draw) {
    const k = seg(t, t0 - 0.1, t0 + 0.3, 'outCubic'); if (k <= 0) return;
    g.save(); g.globalAlpha *= clamp(k * 2, 0, 1); const dy = (1 - k) * 46;
    rr(g, x + 10, y + 12 + dy, w, h, 20); g.fillStyle = 'rgba(28,28,28,0.2)'; g.fill();
    rr(g, x, y + dy, w, h, 20); fs(g, lit ? '#FFE3C4' : '#FFF8EC', lit ? 6 : 4.6);
    if (lit) { rr(g, x - 8, y - 8 + dy, w + 16, h + 16, 26); g.lineWidth = 5; g.strokeStyle = ORANGE; g.stroke(); }
    if (draw) draw(x + w / 2, y + dy + h * 0.42);
    text(g, label, x + w / 2, y + dy + h - 44, { px: 46, weight: 900, color: lit ? '#B4561A' : INK, align: 'center' });
    g.restore();
  }
  // a little clip glyph (a play mark in a filmstrip) for the library tiles; the walk and death tiles draw a pose silhouette
  function clipGlyph(g, cx, cy, kind, t) {
    g.save(); g.translate(cx, cy); rr(g, -86, -54, 172, 108, 12); fs(g, '#262A31', 3.4);
    for (let i = 0; i < 5; i++) { g.fillStyle = '#F3E3C8'; g.fillRect(-76 + i * 34, -48, 16, 8); g.fillRect(-76 + i * 34, 40, 16, 8); }
    const sw = Math.sin(t * 6) * 0.35;
    g.lineCap = 'round'; g.lineWidth = 7; g.strokeStyle = '#F2C37A';
    const fig = { idle: [[0, -26], [0, 12], [-14, 34], [14, 34], [-18, -2], [18, -2]],
      attack: [[0, -26], [0, 12], [-16, 34], [16, 34], [-20, -6], [40 + sw * 20, -22]],
      walk: [[0, -26], [0, 12], [-20 * (1 + sw), 34], [20 * (1 + sw), 34], [-16, 4], [16, -4]],
      death: [[-30, 20], [10, 24], [34, 30], [34, 18], [-16, 30], [0, 34]] }[kind];
    g.beginPath(); g.arc(fig[0][0], fig[0][1] - 10, 9, 0, 7); g.fillStyle = '#F2C37A'; g.fill();
    g.beginPath(); g.moveTo(fig[0][0], fig[0][1]); g.lineTo(fig[1][0], fig[1][1]); g.lineTo(fig[2][0], fig[2][1]); g.moveTo(fig[1][0], fig[1][1]); g.lineTo(fig[3][0], fig[3][1]);
    g.moveTo(fig[0][0], fig[0][1] + 6); g.lineTo(fig[4][0], fig[4][1]); g.moveTo(fig[0][0], fig[0][1] + 6); g.lineTo(fig[5][0], fig[5][1]); g.stroke();
    g.restore();
  }
  // the export's drawn file list (a folder window): rows land at their words
  const FILES = [['rigged.glb', 'the rigged figure', 'rigged'], ['idle.glb', 'skeleton only', 'clip0'], ['attack.glb', 'skeleton only', 'clip1'],
    ['walk.glb', 'skeleton only', 'clip2'], ['death.glb', 'skeleton only', 'clip3'], ['still.glb', 'the baked pose', 'still']];
  function fileList(g, t, x, y, w, times) {
    const rh = 86, h = 120 + FILES.length * rh;
    rr(g, x + 12, y + 14, w, h, 22); g.fillStyle = 'rgba(28,28,28,0.2)'; g.fill();
    rr(g, x, y, w, h, 22); fs(g, '#FFF8EC', 4.6);
    g.save(); rr(g, x, y, w, 76, 22); g.clip(); g.fillStyle = '#E3D3C3'; g.fillRect(x, y, w, 76); g.restore();
    g.beginPath(); g.moveTo(x, y + 76); g.lineTo(x + w, y + 76); g.lineWidth = 3.4; g.strokeStyle = INK; g.stroke();
    // a folder glyph and the folder's name
    MKD.poly(g, [x + 34, y + 24, x + 64, y + 24, x + 72, y + 32, x + 100, y + 32, x + 100, y + 58, x + 34, y + 58]); fs(g, '#F2C37A', 3);
    text(g, 'models/korvenia/', x + 120, y + 40, { px: 40, weight: 900, color: INK });
    FILES.forEach(([name, note, key], i) => {
      const t0 = times[key], k = seg(t, t0 - 0.05, t0 + 0.3, 'outCubic'); if (k <= 0) return;
      const ry = y + 100 + i * rh, dx = (1 - k) * 60, lit = t >= t0 && t < t0 + 1.1;
      g.save(); g.globalAlpha *= clamp(k * 2, 0, 1);
      if (lit) { rr(g, x + 16, ry - 6, w - 32, rh - 10, 14); g.fillStyle = 'rgba(236,149,71,0.24)'; g.fill(); g.lineWidth = 3; g.strokeStyle = ORANGE; g.stroke(); }
      rr(g, x + 36 + dx, ry + 8, 44, 56, 6); fs(g, key === 'rigged' ? TEAL : key === 'still' ? '#B79BD6' : '#F2C37A', 3);
      text(g, name, x + 104 + dx, ry + 36, { px: 46, weight: 900, color: INK, mono: true });
      text(g, note, x + w - 36 + dx, ry + 36, { px: 34, weight: 800, color: '#6A6A6A', align: 'right' });
      g.restore();
    });
    return h;
  }

  // ---------------------------------------------------------------- screens (16:9) and their clip chains
  const BIG = [130, 90, 1152, 648], MID = [100, 140, 960, 540], WIDE = [180, 70, 1328, 747], SMALL = [1220, 330, 580, 326];
  const RIG2 = [['t2_kwire_v', 't2_kwire', 3], ['t2_kattack_v', 't2_kattack', null, 0.4]];
  const PROPS = [['t2_nattack_v', 't2_nattack', 3], ['t2_squeen_v', 't2_squeen', null]];
  const LIB = [['t2_nattack_v', 't2_nattack', 3], ['t2_kattack_v', 't2_kattack', null, 2.0]];
  const KORV = [['t2_klineup_v', 't2_klineup', 3], ['t2_kattack_v', 't2_kattack', null, 3.2]];
  const SOL = [['t2_slineup_v', 't2_slineup', 3], ['t2_sturn_v', 't2_slineup', null]];
  const GAME = [['t2_game_v', 't2_game', null, 4.0]];
  const BG = '#F4C98E', LAV = '#D9C6E8', MINT = '#BFD9D6', DARK = '#262A31';

  FILM.seq({
    id: 'T2', title: 'Rig, animation, export', chapter: 'Rig, animation, export', from: L4, bg: BG,
    sound(S) {
      S.cue('whoosh_2', L4 + 0.05, { x: 960 }); S.cue('click', T.skel + 0.1, { x: 1400 });
      S.cue('pop', T.sabres, { x: 1250 }); S.cue('pop', T.muskets, { x: 1550 }); S.cue('pop', T.spears, { x: 1250 }); S.cue('pop', T.staffs, { x: 1550 });
      S.cue('whoosh_2', L5 + 0.05, { x: 960 }); S.cue('page_flip', T.from + 0.1, { x: 1400 });
      S.cue('whoosh_2', L6 + 0.05, { x: 960 }); S.cue('typing', T.blender + 0.1, { x: 600 }); S.cue('ding', T.baked + 0.2, { x: 1300 });
    },
    shots: [
      // ---------------------------------------------------------------- L4 step four, the rig: the card; the hero; a skeleton starts on a board
      { at: L4, name: 'STEP 4 · THE RIG card over the studio; the hero presents; a drawn humanoid skeleton begins on a board', in: { type: 'wipe', dir: 'right' }, push: { from: 1.0, to: 1.03, x: 960, y: 560 },
        draw(c) {
          const g = c.g, t = c.t; MK.room(c);
          board(g, 220, 330, 760, 560, seg(t, L4 + 0.5, L4 + 0.9, 'outCubic'), '#FFF3E2');
          if (t > L4 + 0.7) { skeleton(g, 600, 720, 0.95, clamp((t - (L4 + 0.8)) / 1.6 * 14, 0, 14)); MK.chip(g, 'MESHY · AUTO-RIG', 600, 400, { px: 40, color: TEAL }); }
          hero(c, { x: 1420, y: 1040, s: 0.62, face: -1, pose: t > T.rig + 0.4 ? 'point' : 'stand', look: [1, -0.1], turn: 0.4, expr: 'happy', blinks: [L4 + 1.6] });
          STAGE.chapterCard(c, L4 + 0.05, L4 + 2.0, 'Step 4 · The rig');
        } },
      // ---------------------------------------------------------------- the auto-rig on the monitor (wireframe, then the attack), the 24 bones beside it
      { at: T.auto, name: 'the rig on the monitor: the Korvenia king\'s wireframe, then his attack clip; beside it the skeleton completes to 24 bones, counted',
        clips: chain(MID, RIG2),
        draw(c) {
          const g = c.g, t = c.t; MK.room(c); monitorStand(g, MID, MK.ROOM.floorY); screenWithClip(c, RIG2);
          MK.chip(g, 'KORVENIA · KING · RIGGED', MID[0] + MID[2] / 2, 760, { px: 38, color: C.VIOLET || '#7A5BA6' });
          board(g, 1190, 110, 640, 820, 1, '#FFF3E2');
          const n = 14 + clamp((t - T.auto) / Math.max(0.8, T.skel - T.auto + 0.4), 0, 1) * 10;
          skeleton(g, 1510, 660, 0.9, n);
          const cnt = Math.min(24, Math.floor(n));
          MK.bigText(g, cnt + ' bones', 1510, 236, { px: 84, color: cnt >= 24 ? '#FFE08A' : '#FFFFFF' });
          if (t > T.skel) MK.chip(g, 'one humanoid skeleton', 1510, 990, { px: 38, color: TEAL });
          else MK.chip(g, 'the same for every figure', 1510, 990, { px: 38, color: ORANGE });
        } },
      // ---------------------------------------------------------------- the hand bones carry the props
      { at: T.hand, name: 'the hand bones light; a Kwind-09 knight attacks and a Solforiz queen turns on the monitor; four prop tiles land on their words: sabres, muskets, spears, staffs',
        clips: chain(MID, PROPS),
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, LAV); screenWithClip(c, PROPS);
          MK.chip(g, 'HAND BONES CARRY THE PROPS', MID[0] + MID[2] / 2, 740, { px: 38, color: ORANGE });
          // a small skeleton under the monitor with its hands lit
          skeleton(g, 250, 1000, 0.36, 24, { lit: 0.6 + 0.4 * Math.sin(t * 5) });
          const P = [['sabre', 'Sabres', T.sabres], ['musket', 'Muskets', T.muskets], ['spear', 'Spears', T.spears], ['staff', 'Staffs', T.staffs]];
          P.forEach(([kind, label, t0], i) => {
            const x = 1130 + (i % 2) * 360, y = 140 + Math.floor(i / 2) * 400, lit = t >= t0 && t < t0 + 0.9;
            tile(g, t, t0, x, y, 330, 360, label, lit, (cx, cy) => propIcon(g, kind, cx, cy, 0.95, lit ? Math.sin((t - t0) * 9) * 0.12 : 0));
          });
          hero(c, { x: 620, y: 1070, s: 0.36, face: 1, pose: 'point', look: [1, -0.4], turn: 0.5, expr: 'happy', blinks: [T.hand + 1.3] });
        } },
      // ---------------------------------------------------------------- L5 step five, the animation library: the card; a library cabinet
      { at: L5, name: 'STEP 5 · THE ANIMATION LIBRARY card; Meshy\'s library as a cabinet of clip drawers; the hero opens a drawer', in: { type: 'wipe', dir: 'right' }, push: { from: 1.0, to: 1.03, x: 960, y: 600 },
        draw(c) {
          const g = c.g, t = c.t; MK.room(c);
          const k = seg(t, L5 + 0.4, L5 + 0.8, 'outCubic');
          if (k > 0) {
            g.save(); g.globalAlpha *= clamp(k * 2, 0, 1); const cx = 760, cy = 420 + (1 - k) * 40;
            rr(g, cx - 330, cy, 660, 470, 18); fs(g, '#8A5A34', 4.6);
            for (let r = 0; r < 3; r++) for (let q = 0; q < 2; q++) {
              const dx = cx - 300 + q * 305, dy = cy + 26 + r * 148, open = r === 1 && q === 0 ? seg(t, L5 + 1.2, L5 + 1.8, 'outCubic') * 60 : 0;
              rr(g, dx - open * 0.2, dy + open * 0.15, 290, 128, 12); fs(g, '#C28A52', 3.4);
              rr(g, dx + 110, dy + 22, 70, 20, 8); fs(g, '#F2C37A', 3);
              text(g, ['IDLE', 'ATTACK', 'WALK', 'DEATH', 'HIT', 'RUN'][r * 2 + q], dx + 145, dy + 84, { px: 34, weight: 900, color: '#FFF3E2', align: 'center' });
            }
            MK.chip(g, 'MESHY · ANIMATION LIBRARY', cx, cy - 40, { px: 40, color: TEAL });
            g.restore();
          }
          hero(c, { x: 1460, y: 1040, s: 0.62, face: -1, pose: t > L5 + 1.0 ? 'point' : 'stand', look: [1, -0.1], turn: 0.4, expr: 'happy', blinks: [L5 + 1.9] });
          STAGE.chapterCard(c, L5 + 0.05, L5 + 2.0, 'Step 5 · The animation library');
        } },
      // ---------------------------------------------------------------- the four clips per piece: idle, attack, walk, death
      { at: T.from, name: 'clips for each piece: on the monitor a Kwind-09 knight attacks, then the Korvenia king; four clip tiles light on their words: idle, attack, walk, death',
        clips: chain(MID, LIB),
        draw(c) {
          const g = c.g, t = c.t; MK.room(c); monitorStand(g, MID, MK.ROOM.floorY); screenWithClip(c, LIB);
          MK.chip(g, 'ONE SET OF CLIPS PER PIECE', MID[0] + MID[2] / 2, 760, { px: 38, color: TEAL });
          const L = [['idle', 'Idle', T.idle], ['attack', 'Attack', T.attack], ['walk', 'Walk', T.walk], ['death', 'Death', T.death]];
          L.forEach(([kind, label, t0], i) => {
            const x = 1160 + (i % 2) * 350, y = 120 + Math.floor(i / 2) * 390, lit = t >= t0 && t < (L[i + 1] ? L[i + 1][2] : t0 + 1.2);
            tile(g, t, Math.min(t0, T.from + 0.4 + i * 0.25), x, y, 320, 350, label, lit, (cx, cy) => clipGlyph(g, cx, cy, kind, t));
          });
        } },
      // ---------------------------------------------------------------- a Korvenian piece draws and fires
      { at: T.korv, name: 'Korvenia: the line-up, then the king\'s attack clip, wide on the monitor; the hero watches',
        clips: chain(WIDE, KORV),
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, DARK); screenWithClip(c, KORV);
          MK.chip(g, 'KORVENIA · DRAW AND FIRE', WIDE[0] + WIDE[2] / 2, 900, { px: 44, color: '#7A5BA6' });
          hero(c, { x: 1740, y: 1060, s: 0.46, face: -1, look: [1, -0.5], turn: 0.4, expr: 'happy', blinks: [T.korv + 1.1] });
          if (t > T.fires) { const k = seg(t, T.fires, T.fires + 0.3, 'outCubic'); g.save(); g.globalAlpha *= k; propIcon(g, 'musket', 1650, 500, 0.9, -0.2); g.restore(); }
        } },
      // ---------------------------------------------------------------- a Solforiz piece swings a piston maul
      { at: T.sol, name: 'Solforiz: the line-up, then a piece turning, wide on the monitor; a drawn piston maul swings beside it',
        clips: chain(WIDE, SOL),
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, '#3A3F48'); screenWithClip(c, SOL);
          MK.chip(g, 'SOLFORIZ · PISTON MAUL', WIDE[0] + WIDE[2] / 2, 900, { px: 44, color: ORANGE });
          // the maul: a haft and a piston head, swinging
          const a = -0.9 + Math.sin(seg(t, T.maul - 0.2, T.maul + 0.6, 'inOutCubic') * Math.PI) * 1.4;
          g.save(); g.translate(1720, 860); g.rotate(a); g.lineCap = 'round';
          for (const [lw, col] of [[22, INK], [12, '#7A5532']]) { g.beginPath(); g.moveTo(0, 0); g.lineTo(0, -280); g.lineWidth = lw; g.strokeStyle = col; g.stroke(); }
          rr(g, -70, -360, 140, 90, 14); fs(g, '#9AA3AE', 4.6); rr(g, -96, -340, 26, 50, 6); fs(g, '#6E747E', 3.4); rr(g, 70, -340, 26, 50, 6); fs(g, '#6E747E', 3.4);
          g.restore();
        } },
      // ---------------------------------------------------------------- L6 step six, the export: the card; the terminal runs the Blender script; the game on a small screen
      { at: L6, name: 'STEP 6 · THE EXPORT card; the terminal runs the creator\'s Blender 5.2 script; the game it feeds plays on a small screen', in: { type: 'wipe', dir: 'right' },
        clips: chain(SMALL, GAME),
        draw(c) {
          const g = c.g, t = c.t; MKD.bg(c, MINT); screenWithClip(c, GAME);
          MK.chip(g, 'THE GAME', SMALL[0] + SMALL[2] / 2, SMALL[1] - 56, { px: 38, color: TEAL });
          const lines = [
            { who: 'shell', text: 'blender -b --python army_game_export.py' },
            { who: 'out', text: 'Blender 5.2 · Korvenia army', lit: t > T.blender && t < T.turns },
            { who: 'out', text: 'rig: 24 bones · clips: 4' },
            { who: 'out', text: 'writing game files…', lit: t > T.files },
          ];
          const typed = (t - (L6 + 0.9)) * 40;
          slideIn(g, t, L6 + 0.6, 0, 40, () => MK.term(g, 90, 320, 1030, 560, { title: 'army_game_export.py', lines, typed: Math.max(0, typed), px: 36, cursor: true }));
          hero(c, { x: 1510, y: 1060, s: 0.4, face: -1, pose: t > T.blender ? 'point' : 'stand', look: [1, -0.2], turn: 0.4, expr: 'happy', blinks: [L6 + 2.2] });
          STAGE.chapterCard(c, L6 + 0.05, L6 + 2.0, 'Step 6 · The export');
        } },
      // ---------------------------------------------------------------- the files it writes
      { at: T.rigged, name: 'the files the script writes, landing on their words: rigged.glb, then idle/attack/walk/death.glb (skeleton only, one per clip), then still.glb (the baked pose); the hero raises both arms', push: { from: 1.0, to: 1.03, x: 760, y: 560 },
        draw(c) {
          const g = c.g, t = c.t; MK.room(c);
          const times = { rigged: T.rigged + 0.1, clip0: T.skonly, clip1: T.skonly + 0.25, clip2: T.skonly + 0.5, clip3: T.skonly + 0.75, still: T.baked + 0.2 };
          fileList(g, t, 260, 150, 1000, times);
          // the figure the files are for, drawn small: a skeleton beside the list, then a pose stamp for still.glb
          skeleton(g, 1440, 700, 0.55, 24, { lit: 0 });
          if (t > T.baked) { const k = seg(t, T.baked + 0.2, T.baked + 0.5, 'outBack'); g.save(); g.translate(1500, 360); g.scale(k, k); MK.chip(g, 'STILL POSE · BAKED', 0, 0, { px: 38, color: '#7A5BA6' }); g.restore(); }
          hero(c, { x: 1730, y: 1050, s: 0.46, face: -1, pose: t > T.baked + 0.3 ? 'arms_up' : 'point', look: [1, -0.2], turn: 0.4, expr: 'happy', blinks: [T.rigged + 1.4] });
        } },
    ],
  });
})();
