/* C07 · THE EDIT, AND THE REVIEW ("Join the clips" to "eight and a half minutes")
   The join: beat 1's two clips (the last frame of clip 1, the first of clip 2) slide together into one cut. The colour fix:
   beat 1 at 6.5 s, the police glow pink as delivered, then red as fixed. The review: three fresh reviewers (small Claude Code
   windows, never faces) slide in at right as the voice names them; the finished cut sits on the dark monitor at left, on its
   old last frame; the Picture reviewer's window gets a red FAIL stamp at "failed it". The old ending plays (43.8–45.1 s): he
   turns his back and walks to the gate; ESCAPE. The new cut holds on frame 1048: he faces us, the officer points. The push-ins
   (the bakery and the gate, wide and pushed in, the crop marked), the platter's extra second, the loudness meter (−17.1 to
   −16.2 LUFS, target −16). The studio clock: 07:27:53 to 07:36:20, 8 min 27 s. Stills from tools/media/c06_07.sh. */
(function () {
  'use strict';
  const P = 'out/media/omc/c06_07/';
  MK.add(['c_join_a', 'c_join_b', 'c_pink', 'c_red', 'c_old_in', 'c_old_last', 'c_f1048', 'c_full_in', 'c_bak_wide', 'c_bak_push',
    'c_gate_wide', 'c_gate_push', 'c_platter'].reduce((m, k) => { m[k] = P + k + '.jpg'; return m; }, {}));
  MK.addClips({ omc_old_cut: { src: 'out/media/film/OMC_beat1_before_recut.mp4' }, omc_full: { src: 'out/media/film/OMC_full_90s.mp4' } });
  const { W } = FILM.from(FILM.W('Join the clips'));
  const { seg, lerp } = FILM;
  const T = { open: W('Join the clips'), clips: W('clips'), pull: W('Pull the police'), police: W('police'), glow: W('glow'), pink: W('pink'), red: W('red'),
    three: W('Then three agents'), judged: W('The picture reviewer'), failed: W('failed it'),
    last: W('In the last second'), turns: W('turns'), walks: W('walks'), escape: W('escape'), opposite: W('opposite'),
    so: W('So the cut holds'), holds: W('holds'), frame: W('the frame'), faces: W('faces us'), points: W('points'), hall: W('hall'),
    push: W('Push in'), bakery: W('bakery'), give: W('Give the platter'), onemore: W('one more second'), bring: W('Bring the sound'), target: W('target'),
    from: W('From the clips'), arriving: W('arriving'), fixed: W('fixed cut'), eight: W('eight and a half') };
  T.gate1 = W('gate', { after: T.last }); T.gate2 = W('the gate', { after: T.push });
  // the three cards land on their nouns ("one for the picture, one for the sound, one for the entry text"), not on "one for"
  T.picture = W('picture', { after: T.three }); T.sound = W('sound', { after: T.picture }); T.entry = W('entry', { after: T.sound });
  T.judgedW = W('judged', { after: T.judged }); T.alone = W('alone', { after: T.judged });
  const INK = '#1c1c1c', TEAL = '#3A8594', ORANGE = '#EC9547', RED = '#D9443B', DARK = '#2B2F36', YEL = '#FFD04A', BG = '#D3E5E2';
  const fade = (g, a, fn) => { if (a <= 0) return; g.save(); g.globalAlpha *= Math.min(1, a); fn(); g.restore(); };
  const MON = [110, 250, 1040, 585];
  const REV = [['PICTURE', T.picture], ['SOUND', T.sound], ['ENTRY TEXT', T.entry]];
  const RX = 1530, RY = [200, 500, 800];
  function stamp(g, text, x, y, k, col) {   // a rubber stamp lands: big and faint to its size, tilted
    if (k <= 0) return; const e = 1 - Math.pow(1 - Math.min(1, k), 3), s = 1 + 0.7 * (1 - e);
    g.save(); g.globalAlpha *= Math.min(1, k * 3); g.translate(x, y); g.rotate(-0.14); g.scale(s, s);
    g.font = "900 84px 'Nunito', 'Inter', sans-serif"; const w = g.measureText(text).width + 70;
    g.beginPath(); g.roundRect(-w / 2, -58, w, 116, 16); g.fillStyle = 'rgba(255,255,255,0.92)'; g.fill(); g.lineWidth = 10; g.strokeStyle = col; g.stroke();
    g.fillStyle = col; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(text, 0, 6); g.restore();
  }
  // a chip that rises into place from t0
  function chipIn(g, text, x, y, t, t0, o) { const k = MKC.slideIn(t, t0, 0.35); if (k > 0) fade(g, k * 2, () => MK.chip(g, text, x, y + (1 - k) * 30, Object.assign({ px: 48 }, o))); }
  // a print sliding in from the side (dx px) from t0
  function printIn(g, key, r, t, t0, dx, o) { const k = MKC.slideIn(t, t0, 0.45); if (k > 0) fade(g, k * 2, () => MKC.still(g, key, r[0] + (1 - k) * dx, r[1], r[2], r[3], o)); return k; }
  // the crop a push-in keeps (u0, v0, u1, v1 of the frame), dashed over the wide print
  function cropBox(g, key, r, c, k) {
    if (k <= 0) return; const a = MKC.at(key, r[0], r[1], r[2], r[3], {}, c[0], c[1]), b = MKC.at(key, r[0], r[1], r[2], r[3], {}, c[2], c[3]);
    g.save(); g.globalAlpha *= Math.min(1, k * 2); g.setLineDash([18, 12]); g.lineDashOffset = -k * 30;
    g.lineWidth = 12; g.strokeStyle = INK; g.strokeRect(a[0], a[1], b[0] - a[0], b[1] - a[1]);
    g.lineWidth = 6; g.strokeStyle = YEL; g.strokeRect(a[0], a[1], b[0] - a[0], b[1] - a[1]); g.restore();
  }
  // the pause badge: two bars in a dark pill, and a word
  function holdBadge(g, x, y, k) {
    if (k <= 0) return; const s = MKC.pop(k); g.save(); g.translate(x, y); g.scale(s, s);
    MK.rr(g, -170, -50, 340, 100, 50); MK.fs(g, DARK, 4.6);
    MK.rr(g, -122, -26, 18, 52, 5); g.fillStyle = YEL; g.fill(); MK.rr(g, -94, -26, 18, 52, 5); g.fill();
    MKC.text(g, 'HOLD', 44, 4, { px: 56, weight: 900, color: '#FFFFFF', align: 'center' }); g.restore();
  }
  // the studio's wall clock (digital, as C01's): h:m:s from seconds of the day
  const hms = s => { s = Math.round(s); const p = n => String(n).padStart(2, '0'); return p(Math.floor(s / 3600)) + ':' + p(Math.floor(s / 60) % 60) + ':' + p(s % 60); };
  function wallClock(g, x, y, text, glow) {
    const w = 520, h = 150; g.save();
    MK.line(g, x, y - h / 2 - 30, x, y - h / 2, 5, INK); g.beginPath(); g.arc(x, y - h / 2 - 32, 7, 0, 7); MK.fs(g, '#8E96A0', 3);
    MK.rr(g, x - w / 2 + 8, y - h / 2 + 10, w, h, 22); g.fillStyle = 'rgba(28,28,28,0.2)'; g.fill();
    MK.rr(g, x - w / 2, y - h / 2, w, h, 22); MK.fs(g, '#2E323A', 4.6);
    MK.rr(g, x - w / 2 + 16, y - h / 2 + 14, w - 32, h - 28, 12); MK.fs(g, '#12151B', 2.6);
    if (glow > 0) { g.save(); g.globalAlpha *= glow; MK.rr(g, x - w / 2 + 16, y - h / 2 + 14, w - 32, h - 28, 12); g.fillStyle = 'rgba(255,200,97,0.18)'; g.fill(); g.restore(); }
    if (text) MK.text(g, text, x, y + 4, { px: 88, mono: true, w: 700, align: 'center', color: '#FFC861' });
    g.restore();
  }
  const CLK0 = 7 * 3600 + 27 * 60 + 53, CLK1 = 7 * 3600 + 36 * 60 + 20;   // the clips in, the fixed cut (commit times)

  // the old ending and the new cut, on the same big monitor
  const BIG = [120, 110, 1280, 720];
  const at = (u, v) => [BIG[0] + u * BIG[2], BIG[1] + v * BIG[3]];

  FILM.seq({
    id: 'C07', title: 'The edit, and the review', chapter: 'The edit, and the review', from: T.open,
    sound(S) {
      S.cue('toggle_on', T.red, { x: 1390 });
      REV.forEach(([, t], i) => S.cue('card_land_' + (1 + i), t + 0.1, { x: RX })); S.cue('stamp_yes', T.failed + 0.05, { x: RX });
      S.cue('wrong', T.escape, { x: 760 });
      S.cue('freeze', T.holds, { x: 760 });
      S.cue('whoosh', T.bakery, { x: 960 });
      S.cue('clock_spin', T.fixed, { x: 1290 });
    },
    shots: [
      { at: T.open, name: 'the join: beat 1\'s clip 1 (its last frame) and clip 2 (its first) slide together into one cut',
        in: { type: 'wipe', dir: 'right' }, push: { from: 1.0, to: 1.02, x: 960, y: 560 },
        draw(c) {
          const g = c.g, t = c.t;
          MKB.bg(c, BG);
          const k = FILM.ease.inOutCubic(seg(t, T.open + 0.05, T.open + 0.5)), gap = lerp(260, 0, k), w = 700, h = 394, y = 370;
          MKC.still(g, 'c_join_a', 960 - w - gap / 2 - 14, y, w, h, {});
          MKC.still(g, 'c_join_b', 960 + gap / 2 + 14, y, w, h, {});
          const kj = seg(t, T.open + 0.5, T.open + 0.75);
          if (kj > 0) { g.save(); g.lineCap = 'round'; g.beginPath(); g.moveTo(960, y + h / 2 - (h / 2 + 40) * kj); g.lineTo(960, y + h / 2 + (h / 2 + 40) * kj); g.lineWidth = 16; g.strokeStyle = INK; g.stroke(); g.lineWidth = 9; g.strokeStyle = YEL; g.stroke(); g.restore(); }
          chipIn(g, 'CLIP 1', 960 - w / 2 - 14, y + h + 80, t, T.clips, { color: DARK });
          chipIn(g, 'CLIP 2', 960 + w / 2 + 14, y + h + 80, t, T.clips + 0.1, { color: '#5A6472' });
          STAGE.chapterCard(c, T.open + 0.05, T.open + 1.9, 'The edit, and the review');
        } },
      { at: T.pull, name: 'the colour fix at 6.5 s of beat 1: the police glow pink as delivered, then red',
        in: { type: 'cut' }, push: { from: 1.0, to: 1.03, x: 960, y: 500 },
        draw(c) {
          const g = c.g, t = c.t;
          MKB.bg(c, BG);
          const L = [110, 300, 760, 428], R = [1050, 300, 760, 428];
          printIn(g, 'c_pink', L, t, T.pull, -300, {});
          const kr = printIn(g, 'c_red', R, t, T.pink + 0.25, 300, {});
          MKC.arrow(g, 912, 514, 1012, 514, seg(t, T.pink + 0.35, T.pink + 0.6), { color: ORANGE, bend: 0, lw: 12, head: 30 });
          chipIn(g, 'beat 1 · 6.5 s', 960, 170, t, T.glow, { color: DARK });
          chipIn(g, 'PINK', L[0] + L[2] / 2, L[1] + L[3] + 90, t, T.pink, { color: '#C2508F', px: 52 });
          if (kr > 0) chipIn(g, 'RED', R[0] + R[2] / 2, R[1] + R[3] + 90, t, T.red, { color: RED, px: 52 });
          STAGE.chapterCard(c, T.open + 0.05, T.open + 1.9, 'The edit, and the review');
        } },
      { at: T.three, name: 'three reviewers slide in as they are named; the cut on the monitor at its old last frame; FAIL lands on Picture', in: { type: 'cut' },
        clips: [{ name: 'omc_old_cut', rect: MON, srcIn: 44.6, audio: false, poster: 'omc_old_end', to: 0.01, hold: 'omc_old_end' }],
        draw(c) {
          const t = c.t, g = c.g;
          MKB.bg(c, BG);
          MKC.clip(c, { bezel: 'monitor', stand: true, label: 'THE FIRST CUT' });
          // "The picture reviewer judged the picture alone": Picture steps forward, the other two dim, a scan line reads the cut
          const fk = seg(t, T.judged, T.judged + 0.4, 'outCubic');
          REV.forEach(([role, at], i) => {
            const k = seg(t, at, at + 0.4); if (k <= 0) return; const e = 1 - Math.pow(1 - k, 3);
            g.save(); g.globalAlpha *= Math.min(1, k * 2.5) * (i ? 1 - 0.6 * fk : 1); g.translate((1 - e) * 420, 0);
            if (!i && fk > 0) { const sc = 1 + 0.12 * fk; g.translate(RX, RY[0]); g.scale(sc, sc); g.translate(-RX, -RY[0]); }
            MK.reviewer(g, 'r' + i, RX, RY[i], 0.82, { role, px: 48 });
            g.restore();
          });
          const sk = seg(t, T.judgedW, T.failed), sx = MON[0] + MON[2] * FILM.ease.inOutCubic(sk);
          if (sk > 0 && sk < 1) fade(g, Math.min(1, sk * 8, (1 - sk) * 8), () => {
            g.fillStyle = 'rgba(255,208,74,0.18)'; g.fillRect(MON[0], MON[1], sx - MON[0], MON[3]);
            MK.line(g, sx, MON[1], sx, MON[1] + MON[3], 14, INK); MK.line(g, sx, MON[1], sx, MON[1] + MON[3], 7, YEL);
          });
          chipIn(g, 'PICTURE ALONE · NO SOUND', MON[0] + MON[2] / 2 + 60, 150, t, T.alone, { color: DARK, px: 52 });
          stamp(g, 'FAIL', RX, RY[0] - 6, seg(t, T.failed, T.failed + 0.22), RED);
        } },
      { at: T.last, name: 'the old ending plays (the first cut, 42.4–45.1 s): he turns his back and walks to the gate; then the held last frame, the way he goes, ESCAPE',
        in: { type: 'cut' },
        clips: [{ name: 'omc_old_cut', rect: BIG, srcIn: 42.4167, audio: false, poster: 'c_old_in', to: 2.65, hold: 'c_old_last' }],
        draw(c) {
          const g = c.g, t = c.t;
          MKB.bg(c, BG);
          MKC.clip(c, { bezel: 'monitor', stand: true });
          chipIn(g, 'THE FIRST CUT', 1660, 170, t, T.last, { color: TEAL });
          chipIn(g, '43.8 – 45.1 s', 1660, 290, t, T.last + 0.2, { color: DARK });
          // on the held last frame: the way he goes (him to the gate), then ESCAPE
          const him = at(0.34, 0.58), gate = at(0.47, 0.25);
          MKC.arrow(g, him[0] + 30, him[1], gate[0], gate[1] + 20, seg(t, T.gate1, T.gate1 + 0.5), { color: YEL, bend: -0.2, lw: 12 });
          chipIn(g, 'ESCAPE', gate[0] + 60, gate[1] - 115, t, T.escape, { color: RED, px: 64 });
          const mood = t < T.turns ? 'keen' : t < T.escape ? 'doubt' : 'wince';
          MKC.hero(c, { x: 1680, y: 1012, s: 0.6, face: -1, mood, look: [-1, -0.3], turn: 0.35 });
        } },
      { at: T.so, name: 'the new cut holds on frame 1048: he faces us (ringed), the officer\'s pointing hand (ringed)',
        in: { type: 'cut' },
        clips: [{ name: 'omc_full', rect: BIG, srcIn: 42.75, audio: false, poster: 'c_full_in', to: 1.0, hold: 'c_f1048' }],
        draw(c) {
          const g = c.g, t = c.t;
          MKB.bg(c, BG);
          MKC.clip(c, { bezel: 'monitor', stand: true });
          chipIn(g, 'THE NEW CUT', 1660, 170, t, T.so, { color: TEAL });
          holdBadge(g, 1660, 300, seg(t, T.holds, T.holds + 0.4));
          chipIn(g, 'frame 1048', 1660, 420, t, T.frame, { color: DARK });
          const face = at(0.336, 0.42), hand = at(0.545, 0.57);
          MKC.ring(g, face[0], face[1], 150, 175, seg(t, T.faces, T.faces + 0.4), { color: YEL, lw: 10 });
          MKC.ring(g, hand[0] - 30, hand[1], 95, 75, seg(t, T.points, T.points + 0.35), { color: YEL, lw: 10 });
          MKC.hero(c, { x: 1680, y: 1012, s: 0.6, face: -1, mood: t < T.faces ? 'keen' : 'smile', look: [-1, -0.3], turn: 0.35 });
        } },
      { at: T.push, name: 'the push-ins: the bakery and the gate, wide (the kept crop dashed) and pushed in',
        in: { type: 'cut' }, push: { from: 1.0, to: 1.03, x: 960, y: 520 },
        draw(c) {
          const g = c.g, t = c.t;
          MKB.bg(c, BG);
          const rows = [['c_bak_wide', 'c_bak_push', 'BAKERY', 132, T.push, T.bakery, [380 / 1920, 160 / 1080, 1580 / 1920, 835 / 1080]],
            ['c_gate_wide', 'c_gate_push', 'GATE', 592, T.push + 0.25, T.gate2, [160 / 1920, 200 / 1080, 1440 / 1920, 920 / 1080]]];
          rows.forEach(([wide, pushed, lab, y, t0, t1, crop]) => {
            const Lr = [200, y, 560, 315], Rr = [1160, y, 560, 315];
            printIn(g, wide, Lr, t, t0, -260, {});
            cropBox(g, wide, Lr, crop, seg(t, t0 + 0.3, t0 + 0.6));
            MKC.arrow(g, 800, y + 175, 1120, y + 175, seg(t, t1 - 0.1, t1 + 0.25), { color: ORANGE, bend: 0, lw: 12, head: 30 });
            printIn(g, pushed, Rr, t, t1, 260, {});
            chipIn(g, lab, 960, y + 95, t, t1, { color: DARK, px: 52 });
          });
        } },
      { at: T.give, name: 'the platter\'s extra second (1.5 s to 2.5 s); the loudness meter from −17.1 to −16.2 LUFS against the −16 target',
        in: { type: 'cut' }, push: { from: 1.0, to: 1.03, x: 960, y: 520 },
        draw(c) {
          const g = c.g, t = c.t;
          MKB.bg(c, BG);
          // the platter, and its shot's length: 1.5 s, then one more second
          const Pr = [120, 220, 760, 428];
          printIn(g, 'c_platter', Pr, t, T.give, -260, {});
          const kb = MKC.slideIn(t, T.give + 0.25, 0.4), PX = 250, bx = 120, by = 780, bh = 90;
          if (kb > 0) fade(g, kb * 2, () => {
            const grow = FILM.ease.inOutCubic(seg(t, T.onemore, T.onemore + 0.5)), w0 = 1.5 * PX, w1 = w0 + grow * PX;
            MK.rr(g, bx + 8, by + 10, w1, bh, 14); g.fillStyle = 'rgba(28,28,28,0.16)'; g.fill();
            g.save(); MK.rr(g, bx, by, w1, bh, 14); g.clip(); g.fillStyle = TEAL; g.fillRect(bx, by, w0, bh); g.fillStyle = ORANGE; g.fillRect(bx + w0, by, w1 - w0, bh); g.restore();
            MK.rr(g, bx, by, w1, bh, 14); MK.fs(g, null, 4.6);
            MKC.text(g, '1.5 s', bx + w0 / 2, by + bh / 2 + 2, { px: 52, weight: 900, color: '#FFFFFF', align: 'center', outline: true });
            if (grow > 0.6) MKC.text(g, '+1 s', bx + w0 + PX / 2, by + bh / 2 + 2, { px: 52, weight: 900, color: '#FFFFFF', align: 'center', outline: true });
          });
          chipIn(g, '2.5 s', bx + 2.5 * PX + 120, by + bh / 2, t, T.onemore + 0.5, { color: DARK });
          // the loudness meter: −20 to −14 LUFS, the −16 target dashed; the level from −17.1 to −16.2
          const km = MKC.slideIn(t, T.bring, 0.4);
          if (km > 0) fade(g, km * 2, () => {
            g.save(); g.translate((1 - km) * 300, 0);
            const x = 1060, y = 220, w = 740, h = 650, mx = 1120, mw = 620, my = 480, mh = 90, lu = v => mx + (v + 20) / 6 * mw;
            MK.rr(g, x + 10, y + 12, w, h, 24); g.fillStyle = 'rgba(28,28,28,0.18)'; g.fill(); MK.rr(g, x, y, w, h, 24); MK.fs(g, '#2E323A', 4.6);
            MKC.text(g, 'LOUDNESS', x + 40, y + 70, { px: 52, weight: 900, color: '#F2F4F7' });
            MK.rr(g, mx, my, mw, mh, 12); MK.fs(g, '#12151B', 3);
            const v = lerp(-17.1, -16.2, FILM.ease.inOutCubic(seg(t, T.target - 0.1, T.target + 0.5)));
            g.save(); MK.rr(g, mx, my, mw, mh, 12); g.clip(); g.fillStyle = '#6CC08B'; g.fillRect(mx, my, lu(v) - mx, mh); g.restore();
            [-20, -18, -16, -14].forEach(s => { const sx = lu(s); MK.line(g, sx, my + mh, sx, my + mh + 18, 4, '#C9CED6'); MKC.text(g, String(s).replace('-', '−'), sx, my + mh + 60, { px: 48, weight: 800, color: '#C9CED6', align: 'center' }); });
            g.save(); g.setLineDash([14, 10]); MK.line(g, lu(-16), my - 40, lu(-16), my + mh + 8, 7, YEL); g.restore();
            if (t >= T.target) fade(g, seg(t, T.target, T.target + 0.3), () => MKC.text(g, 'TARGET', lu(-16), my - 74, { px: 56, weight: 900, color: YEL, align: 'center', outline: true }));
            MKC.text(g, v.toFixed(1).replace('-', '−') + ' LUFS', x + w / 2, y + h - 70, { px: 72, mono: true, weight: 800, color: '#FFC861', align: 'center' });
            g.restore();
          });
        } },
      { at: T.from, name: 'the studio clock: 07:27:53 as the clips arrive, spinning to 07:36:20 at the fixed cut; 8 min 27 s',
        in: { type: 'cut' }, push: { from: 1.0, to: 1.03, x: 1100, y: 420 },
        draw(c) {
          const g = c.g, t = c.t;
          const L = [];
          if (t >= T.arriving) L.push({ who: 'claude', text: 'clips in' });
          if (t >= T.fixed) L.push({ who: 'claude', text: 'fixed cut' });
          const A = MK.studio(c, { desk: true, laptop: { screen: (q, r) => MK.term(q, r.x - 4, r.y - 4, r.w + 8, r.h + 8, { title: '', px: 48, lines: L, cursor: true }) }, chair: true });
          const spin = seg(t, T.fixed, T.fixed + 0.7), s = lerp(CLK0, CLK1, FILM.ease.inOutCubic(spin));
          wallClock(g, 1290, 230, t >= T.arriving ? hms(s) : '', spin > 0 && spin < 1 ? 1 : 0);
          chipIn(g, '8 min 27 s', 1290, 390, t, T.eight, { color: ORANGE, px: 56 });
          MKC.hero(c, { x: A.hero.x, y: A.hero.y, s: A.hero.s, face: -1, mood: t < T.eight ? 'keen' : 'smile', look: t < T.eight ? [-0.6, -1] : [-1, -0.4], turn: 0.35 });
        } },
    ],
  });
})();
