/* C08 · A SCORE WRITTEN IN CODE ("The music is written in Python" to "when he takes his seat.")
   tools/score_beat1.py in a terminal, typed from "Python", its theme line lit on "every note" and enlarged into its eight notes;
   beat 1's first 18 s on a piano roll: the celesta theme (F major), the pizzicato chase (D minor), the string pad under them, each
   as the voice names it; beat 1's four lanes under its film strip, the chase lane lit, ending at the gift (30 s).
   SILENCE 1 (2 s after "falls."): the film on the monitor with its own sound, the chase stopping dead and the gift falling, the
   lanes' playhead in step. Beat 2's score and the take's own sound around the scrape: the score's gap from 15.0 s, the scrape alone
   at 17.08 s. The theme across the whole 90 s film: back when he gives the gift away, the swell when he takes his seat.
   Every note time is the one tools/score_beat1.py and score_beat2.py write (../../ai-film/one-more-christmas/tools). */
(function () {
  'use strict';
  const M = 'out/media/omc/c08_10/';
  MK.add({ d_strip_b1: M + 'd_strip_b1.jpg', d_gift_a: M + 'd_gift_a.jpg', d_gift_b: M + 'd_gift_b.jpg', d_gift_end: M + 'd_gift_end.jpg',
    d_scrape: M + 'd_scrape.jpg', d_giveback: M + 'd_giveback.jpg', d_seated: M + 'd_seated.jpg' });
  MK.addClips({ omc_full: { src: 'out/media/film/OMC_full_90s.mp4' } });
  // loudness envelopes (tools/media/c08_10.sh: RMS dBFS -60..-5 as '0'..'m'): b1 beat 1's score 0-45 s (10 Hz); b1z the same 24-36 s
  // (25 Hz); b2m beat 2's score 10-24 s; b2t beat 2's first take, its own sound, 10-24 s (25 Hz)
  const ENV = /*ENV*/{"b1":{"hz":10,"t0":0.0,"e":"06]XVUK[OYO]YXZP]V\\V^[V[L]U]W]]T]T_X]Y[]U_Q_Y][X`V_T`\\^]R`S`X_][^RaX_V^^YaTaXXUPNJKXTJKJGVOGCA>76VW[\\ZYXXXY^][ZXWX]\\ZZXVVZ^][ZXVS]^^]]\\\\^^\\\\[[\\\\`_^]]\\\\_^]]\\[XUQNNMLMFED?:>@WTRPONNNKKMLJJLLLIJKLKLLKJKJTRQPNMKLKIJM`YRLKIJ`YSNLJ`YSML`YSL`YQ`X^]cV_SbU_SaW_RbU_SaV_SbU_TaT_SbT_S`V_RcV_S`U_SbU_S`U_SbV_T`U_SKKMPMSSRUOTTQUPTTPUQTUOURRTMROLMFG]^\\[ZXY`^]\\[Y_____^_aa`__]aa`_]]`_^]]\\\\``_^]]``_^^]\\YVVYZ[[_^]\\\\\\\\[[__^]\\\\\\[[[[^]][YZZZZZZZ[ZZZ_][ZXWVUTRQPNLJHD>500"},"b1z":{"hz":25,"t0":24.0,"e":"_[dc^YT`_YURab^WR`_YTTba[XU`_ZSRbb\\WS`_ZTRba\\XT`_ZSSac^WS`_ZUSba[VR`_ZUSbb\\WR`_ZSS``ZXU`_ZSRcc^XT`_YTSaaZWS`_ZUScb\\XR`_ZTSa_\\VS`_ZTSbb^XU`_ZVTa`\\WT`_ZTRMKJIJOMJKRPLMUTNOVUMPUVMPUVMOTWNOSWOORWPORWQNQWRNPWTNOWTMOVUMOUVMOTULMRTKKORJHLOHEHKDI[`_^]\\[[[ZZYYXXXZ`__^]]]]\\[[[ZYX\\a`___`______^^^_baaa````____^"},"b2m":{"hz":25,"t0":10.0,"e":"WVTSSTSRQPNORUU[[YYYXXWVSSSQQTTSRPNMNSTSMIKKORSRNLONKOSRQOLIHNSTPJIILOQQOILMIINPOLIGCELONICDEGJKKGCFEACHHFC@=9>DDA;77889973000000000000000000000000000000000000000000000000000000000000000000000^__^]\\ZYYXWVTTSRRQQP]]]\\[ZZYXXWWVUTTTTSRRRQQQPOONNNMLLOPQQPQQQQONMNNONKIJLLNMMNNONNLMNPPOOOOPOONMMNMMLLMMNLIGGV]]]]]]]\\]\\\\]]]ccbbbb``___^^^^]]]\\]]]]]acbbaaa``"},"b2t":{"hz":25,"t0":10.0,"e":"<=?>?==><>=;==?=<>=>>@>=><>>@<>?>?=?B@>BAAB@?><<=:><>>>?;?=>>=@;?>=<<>>>;>A????>?>?@A@?B<@==?HCA?><9?<<><?===;>=>=?>??>?@<<>?@<??>>;?>@<=<==>>==;:<;;>LPWWUVQLIFCEIJMNKJD<8887869IRba_a_VSLC>7967GC<FIF=;9LE>:E<:<:Q[QMSRMPKIHIWZTSKPJIU\\QT\\NQX^a]VMHCYRIEKD=:8898:9;;:<?;:IG===;==?;?<>>?A?@@@A>??AA@ABABDA;0b]Z\\YQKFEDDDCCJPPLJGEBCDDDDFEDGEFEEDDCCBAB?@@??>"}}/*END ENV*/;
  const { W, Wend } = FILM.from(FILM.W('The music is written in Python'));
  const { seg, clamp } = FILM;
  const T = { open: W('The music is written'), python: W('Python'), every: W('every note'), celesta: W('A celesta'), celestaW: W('celesta'),
    fmaj: W('F major'), plucked: W('Plucked'), dmin: W('D minor'), bed: W('A soft bed'), cue: W('Every cue'), chase: W('The chase stops'),
    stops: W('stops dead'), gift: W('gift'), fallsEnd: Wend('falls'), later: W('Later'), silent: W('silent'), scrape: W('scrape'),
    back: W('The theme comes back'), comes: W('comes back'), gives: W('gives the gift away'), swells: W('swells'), seat: W('takes his seat') };
  // SILENCE 1: the shot starts after "falls." (picture only), the film's own sound from q0 to q1, clear of the voice on both sides
  T.p4 = T.fallsEnd + 0.3; T.q0 = T.later - 1.7; T.q1 = T.later - 0.25;
  const P0 = 29.62;                       // the film's second at q0: the chase's last bars, then the gift slips (30.25) and lands
  const MON = [110, 90, 1040, 585];
  const LILAC = '#E9E1F2', LILAC2 = '#EFE7F5', GOLD = '#F2C14E', CHASE = '#E0884A', PADC = '#B79AD8', PADK = '#8C6BB8', MUS = '#8E4FB3',
    TEAL = '#3A8594', RED = '#D14A44', DARK = '#2B2F36', GREY = '#5A6472';

  // ---------------------------------------------------------------- the notes, as the scripts write them (seconds of each beat)
  const TH = ['F5', 'A5', 'C6', 'Bb5', 'A5', 'G5', 'A5', 'F5'], PAT = ['D3', 'A3', 'F3', 'A3', 'D3', 'A3', 'E3', 'A3'];
  const B1 = { first: [], back: [], chase: [], pad: [] }, B1LEN = 45.125, B2 = 45.125;   // beat 2 starts 45.125 s into the 90 s film
  TH.forEach((n, k) => B1.first.push([9.95 + k * 0.74, 0.62, n]));
  TH.forEach((n, k) => B1.back.push([33.55 + k * 0.64, 0.56, n]));
  [[39.4, 'F5'], [40.3, 'A5'], [41.4, 'C6'], [43.0, 'F6']].forEach(([s, n]) => B1.back.push([s, 0.7, n]));
  { const e = 60 / 132 / 2; let t = 0.25, i = 0; while (t < 7.6) { B1.chase.push([t, 0.17, PAT[i % 8]]); t += e; i++; } }   // 132 bpm eighths
  ['A3', 'F3', 'D3'].forEach((n, k) => B1.chase.push([7.75 + k * 0.6, 0.4, n]));                                          // three slowing notes
  { const e = 60 / 150 / 2; let t = 24.1, i = 0; while (t < 29.9) { B1.chase.push([t, 0.15, PAT[i % 8]]); t += e; i++; } }   // the flight, 150 bpm
  [[0, 9.6, ['D3', 'A3']], [9.7, 3.4, ['F3', 'A3', 'C4']], [13.0, 3.0, ['Bb2', 'F3', 'D4']], [15.9, 1.0, ['C3', 'G3', 'E4']], [16.85, 7.15, ['D3', 'F3', 'A3', 'E4']],
    [24.06, 5.9, ['D3', 'A3', 'D4']], [30.1, 3.6, ['A5']], [33.5, 1.9, ['F3', 'A3', 'C4']], [34.8, 1.9, ['E3', 'G3', 'C4']], [36.1, 1.9, ['D3', 'F3', 'A3']],
    [37.4, 1.9, ['Bb2', 'D3', 'F3']], [38.9, 3.4, ['Bb2', 'F3', 'D4', 'C5']], [41.9, 3.2, ['F2', 'C3', 'G3', 'A4']]].forEach(([s, d, ch]) => ch.forEach(n => B1.pad.push([s, d, n])));
  // the theme across the film (film seconds): beat 1 twice, beat 2 at the chair (score_beat2.py: hoof + 0.6, to sits - 0.45) and at the window
  const qc = (30.0 - 0.45 - 22.68) / 7, qw = (43.1 - 0.6 - 37.255) / 7;
  const THEME = { first: B1.first, back: B1.back, chair: TH.map((n, k) => [B2 + 22.68 + k * qc, 0.8, n]), window: TH.map((n, k) => [B2 + 37.255 + k * qw, 0.66, n]) };
  const SWELL = B2 + 30.0;                // the five-note F major pad when he sits

  // ---------------------------------------------------------------- drawing helpers
  // a piano roll over seconds (o.t0..o.t1, midi o.lo..o.hi); groups [{notes, color, k (0..1 of the notes shown, in order), a}]
  function roll(g, x, y, w, h, o, groups) {
    const keys = 64, X = s => x + keys + (s - o.t0) / (o.t1 - o.t0) * (w - keys), rowH = h / (o.hi - o.lo + 1), Y = m => y + (o.hi - m) * rowH;
    MKC.rr(g, x, y, w, h, 16); MKC.fs(g, '#FBF6EE', 4);
    g.save(); MKC.rr(g, x, y, w, h, 16); g.clip();
    for (let m = o.lo; m <= o.hi; m++) { const blk = [1, 3, 6, 8, 10].includes(m % 12);
      if (blk) { g.fillStyle = 'rgba(70,50,90,0.06)'; g.fillRect(x + keys, Y(m), w - keys, rowH); }
      g.fillStyle = blk ? '#3B3540' : '#FFFFFF'; g.fillRect(x, Y(m), keys - (blk ? 22 : 0), rowH); g.strokeStyle = 'rgba(28,28,28,0.22)'; g.lineWidth = 1; g.strokeRect(x, Y(m), keys, rowH); }
    for (let s = Math.ceil(o.t0); s <= o.t1; s++) { g.beginPath(); g.moveTo(X(s), y); g.lineTo(X(s), y + h); g.lineWidth = s % 5 === 0 ? 2.4 : 1; g.strokeStyle = 'rgba(28,28,28,' + (s % 5 === 0 ? 0.28 : 0.1) + ')'; g.stroke(); }
    for (const gr of groups) {
      const N = gr.notes.length, k = gr.k == null ? 1 : gr.k; if (k <= 0) continue;
      g.save(); g.globalAlpha *= gr.a == null ? 1 : gr.a;
      gr.notes.forEach(([s, d, n], i) => {
        const u = clamp(k * N - i, 0, 1); if (u <= 0 || s >= o.t1) return;
        const nx = X(s), nw = Math.max(10, X(Math.min(s + d, o.t1)) - nx - 2), nh = Math.max(8, rowH - 2), sc = MKC.pop(u);
        g.save(); g.globalAlpha *= clamp(u * 3, 0, 1); g.translate(nx, Y(MKC.midi(n)) + rowH / 2); g.scale(sc, sc);
        MKC.rr(g, 0, -nh / 2, nw, nh, Math.min(6, nh / 2)); MKC.fs(g, gr.color, 2.4); g.restore();
      });
      g.restore();
    }
    g.restore(); MKC.rr(g, x, y, w, h, 16); MKC.fs(g, null, 4);
    return { X, Y, rowH };
  }
  // a lane: a white bar, its name chip at the left (x 110), o.lit an outline in its colour
  function lane(g, y, h, name, col, o) {
    o = o || {}; const x = o.x == null ? 440 : o.x, w = o.w == null ? 1380 : o.w;
    MKC.rr(g, x, y, w, h, 16); MKC.fs(g, '#FFFDF8', 3.4);
    if (o.lit > 0) { g.save(); g.globalAlpha *= o.lit; MKC.rr(g, x - 7, y - 7, w + 14, h + 14, 22); g.lineWidth = 8; g.strokeStyle = col; g.stroke(); g.restore(); }
    if (name) MK.chip(g, name, 110, y + h / 2, { px: 48, color: col, align: 'left', ink: col === GOLD ? DARK : '#FFFFFF' });
  }
  // notes as small bars inside a lane (pitch lo..hi from its foot to its top)
  function laneNotes(g, notes, X, y, h, lo, hi, col, o) {
    o = o || {}; const bh = o.bh || 5, Y = m => y + h - 14 - (m - lo) / (hi - lo) * (h - 28);
    g.save(); g.fillStyle = col; g.strokeStyle = 'rgba(28,28,28,0.55)'; g.lineWidth = 1.4;
    for (const [s, d, n] of notes) { const x0 = X(s), x1 = Math.max(x0 + (o.minW || 6), X(s + d)), y0 = Y(MKC.midi(n)) - bh; g.fillRect(x0, y0, x1 - x0, 2 * bh); if (o.ink) g.strokeRect(x0, y0, x1 - x0, 2 * bh); }
    g.restore();
  }
  function dashed(g, x, y0, y1, col, a, lw) {
    if (a <= 0) return; g.save(); g.globalAlpha *= a; g.setLineDash([16, 10]); g.lineWidth = lw || 6; g.strokeStyle = col;
    g.beginPath(); g.moveTo(x, y0); g.lineTo(x, y1); g.stroke(); g.restore();
  }
  // a chip popping in at t0 (MKC's pop: from 35%, settling)
  // a chip landing at t0: a pop (MKC's: from 35%, settling), or with o.rise a quiet rise into place (to keep the pops few)
  function popChip(g, t, t0, text, x, y, o) {
    const k = seg(t, t0, t0 + (o.rise ? 0.4 : 0.32)); if (k <= 0) return null; const s = o.rise ? 1 : MKC.pop(k);
    g.save(); g.globalAlpha *= clamp(k * (o.rise ? 2 : 3), 0, 1); g.translate(x, y + (o.rise ? (1 - FILM.ease.outCubic(k)) * (y > 700 ? -26 : 26) : 0)); g.scale(s, s); const r = MK.chip(g, text, 0, 0, o); g.restore(); return r;
  }
  function clipX(g, x0, x1, fn) { g.save(); g.beginPath(); g.rect(x0, 0, Math.max(0, x1 - x0), 1080); g.clip(); fn(); g.restore(); }

  FILM.seq({
    id: 'C08', title: 'A score written in code', chapter: 'A score written in code', from: T.open,
    sound(S) {
      S.cue('typing', T.python + 0.05, { x: 900 });
      S.cue('pop', T.every + 0.1, { x: 960 });
      S.cue('click', T.stops + 0.02, { x: 1354 });
      S.cue('card_land_1', T.gives + 0.05, { x: 780 });
      S.cue('card_land_2', T.seat + 0.05, { x: 1510 });
    },
    shots: [
      { at: T.open, name: 'the chapter card; tools/score_beat1.py typed from "Python", the theme line lit on "every note" and its eight notes enlarged', in: { type: 'wipe', dir: 'right' },
        push: { from: 1.0, to: 1.03, x: 960, y: 600 },
        draw(c) {
          MKC.bg(c, LILAC); const g = c.g, t = c.t, CODE = MK.TERM.plain, lit = seg(t, T.every - 0.1, T.every + 0.3), on = t >= T.python;
          MK.term(g, 110, 330, 1700, 320, { title: on ? 'tools/score_beat1.py' : '', titlePx: 40, px: 46, typed: on ? (t - T.python) * 110 : 0, cursor: true,
            lines: [{ text: 'import sys, wave, numpy as np', color: '#9AA4B2' }, { text: 'SR=48000; DUR=45.106; N=int(SR*DUR)+1', color: '#9AA4B2' },
              { text: "th=['F5','A5','C6','Bb5','A5','G5','A5','F5']; q=0.74", color: CODE, lit }] });
          // the theme line's eight notes, enlarged, one after another
          TH.forEach((n, k) => popChip(g, t, T.every + 0.05 + k * 0.07, n, 260 + k * 200, 800, { px: 60, color: GOLD, ink: DARK }));
          STAGE.chapterCard(c, T.open + 0.05, T.open + 1.9, 'A score written in code');
        } },
      { at: T.celesta, name: 'beat 1\'s first 18 s on a piano roll: the celesta theme (F major), the pizzicato chase (D minor), the string pad underneath', in: { type: 'cut' },
        push: { from: 1.0, to: 1.025, x: 960, y: 540 },
        draw(c) {
          MKC.bg(c, LILAC2); const g = c.g, t = c.t;
          const r = roll(g, 110, 200, 1700, 660, { t0: 0, t1: 18, lo: 45, hi: 86 }, [
            { notes: B1.pad, color: PADC, k: seg(t, T.bed, T.bed + 0.8), a: 0.8 },
            { notes: B1.chase, color: CHASE, k: seg(t, T.plucked, T.plucked + 1.1) },
            { notes: B1.first, color: GOLD, k: seg(t, T.celestaW, T.celestaW + 0.7) }]);
          popChip(g, t, T.celestaW, 'CELESTA', 1130, 130, { px: 56, color: GOLD, ink: DARK, rise: true });
          popChip(g, t, T.fmaj, 'F MAJOR', 1520, 130, { px: 56, color: GOLD, ink: DARK, rise: true });
          popChip(g, t, T.plucked, 'PIZZICATO', 430, 950, { px: 56, color: CHASE, rise: true });
          popChip(g, t, T.dmin, 'D MINOR', 800, 950, { px: 56, color: CHASE, rise: true });
          popChip(g, t, T.bed, 'STRING PAD', r.X(14.2), 950, { px: 56, color: PADK, rise: true });
        } },
      { at: T.cue, name: 'beat 1\'s lanes under its film strip; the chase lane lit, ending at the gift (30 s); the gift\'s frame ringed', in: { type: 'cut' },
        push: { from: 1.0, to: 1.025, x: 1130, y: 520 },
        draw(c) {
          MKC.bg(c, LILAC2); const g = c.g, t = c.t, PX = 450, PW = 1360, X = s => PX + s / B1LEN * PW;
          MKC.still(g, 'd_strip_b1', PX, 120, PW, PW * 180 / 3200, { frame: 'photo' });
          const rev = B1LEN * FILM.ease.inOutCubic(seg(t, T.cue + 0.1, T.cue + 1.3)), lit = seg(t, T.chase, T.chase + 0.3);
          const L = [['THEME', GOLD, 260, 90], ['CHASE', CHASE, 380, 90], ['PAD', PADK, 500, 90], ['MUSIC', MUS, 620, 140]];
          L.forEach(([n, col, y, h], i) => {
            g.save(); g.globalAlpha *= i === 1 ? 1 : 1 - 0.62 * lit;
            lane(g, y, h, n, col, { lit: i === 1 ? lit : 0 });
            clipX(g, PX, X(rev), () => {
              if (i === 0) laneNotes(g, B1.first.concat(B1.back), X, y, h, 76, 90, GOLD, { bh: 6, ink: true });
              if (i === 1) laneNotes(g, B1.chase, X, y, h, 49, 58, CHASE, { bh: 5, minW: 4 });
              if (i === 2) laneNotes(g, B1.pad, X, y, h, 40, 82, PADC, { bh: 4 });
              if (i === 3) MKC.wave(g, ENV.b1.e, PX, y + h / 2, PW, h - 24, { color: MUS, floor: 0.1, n: 180 });
            });
            g.restore();
          });
          // the chase stops dead at 30 s; the gift
          const d = seg(t, T.stops, T.stops + 0.35, 'outCubic');
          if (d > 0) { dashed(g, X(30), 230, 230 + 560 * d, RED, 1); popChip(g, t, T.stops + 0.1, '30 s', X(30), 840, { px: 52, color: RED }); }
          const gk = seg(t, T.gift, T.gift + 0.4);
          if (gk > 0) { MKC.ring(g, X(29.33), 158, 92, 62, gk, { color: RED, lw: 8 }); popChip(g, t, T.gift, 'THE GIFT', X(30), 945, { px: 52, color: DARK }); }
          // you, under the lanes: keen through the chase, a start when it stops dead, then still for the gift
          MKC.hero(c, { x: 1690, y: 1064, s: 0.38, face: -1, mood: t < T.stops ? 'keen' : t < T.stops + 0.9 ? 'oops' : 'sober', look: [-1, -0.45], turn: 0.3,
            nod: FILM.nod(t, [T.gift + 0.2]) * 0.4 });
        } },
      { at: T.p4, name: 'SILENCE 1: the film on the monitor, its own sound: the chase stops dead and the gift falls; the lanes\' playhead in step', in: { type: 'cut' },
        clips: [{ name: 'omc_full', rect: MON, srcIn: P0 - (T.q0 - T.p4), to: T.q0 - T.p4, audio: false, poster: 'd_gift_a' },
          { name: 'omc_full', rect: MON, srcIn: P0, from: T.q0 - T.p4, to: T.q1 - T.p4, audio: true, gain: -2, fade: [0.06, 0.3], poster: 'd_gift_b', hold: 'd_gift_end' }],
        draw(c) {
          MKC.bg(c, LILAC); const g = c.g, t = c.t, at = s => T.q0 + (s - P0), src = P0 + (Math.min(t, T.q1) - T.q0);
          MKC.clip(c, { bezel: 'monitor' });
          MK.chip(g, 'beat 1 · its own sound', 1530, 150, { px: 48, color: TEAL });
          MKC.litChip(g, t, 'chase music', 1530, 300, T.q0, at(30.0), { color: CHASE, px: 52 });
          MKC.litChip(g, t, 'the gift lands', 1530, 450, at(30.25), at(30.9), { color: RED, px: 52 });
          // beat 1 from 24 to 36 s: the chase's notes and the score's loudness; what has played is lit, the rest dim
          const PX = 450, PW = 1360, X = s => PX + (s - 24) / 12 * PW, E = ENV.b1z;
          lane(g, 760, 110, 'CHASE', CHASE); lane(g, 890, 120, 'MUSIC', MUS);
          const draw = () => { laneNotes(g, B1.chase.filter(n => n[0] >= 24), X, 760, 110, 49, 58, CHASE, { bh: 6, minW: 6 });
            MKC.wave(g, E.e, PX, 950, PW, 100, { color: MUS, floor: 0.1, n: 150 }); };
          g.save(); g.globalAlpha *= 0.28; draw(); g.restore();
          clipX(g, PX, X(src), draw);
          dashed(g, X(30), 750, 1010, RED, 0.8, 4);
          g.save(); g.lineWidth = 6; g.strokeStyle = RED; g.beginPath(); g.moveTo(X(src), 745); g.lineTo(X(src), 1015); g.stroke(); g.restore();
        } },
      { at: T.later, name: 'beat 2: the score and the take\'s own sound, 12-23 s; the score\'s gap from 15.0 s; the scrape alone at 17.08 s', in: { type: 'cut' },
        push: { from: 1.0, to: 1.02, x: 960, y: 540 },
        draw(c) {
          MKC.bg(c, LILAC2); const g = c.g, t = c.t, PX = 440, PW = 1370, X = s => PX + (s - 12) / 11 * PW;
          MKC.still(g, 'd_scrape', 110, 80, 720, 405, { frame: 'photo' });
          const rev = 12 + 11 * FILM.ease.inOutCubic(seg(t, T.later + 0.1, T.later + 1.1)), i0 = (12 - 10) * 25, i1 = (23 - 10) * 25;
          lane(g, 600, 170, 'MUSIC', MUS, { x: 430, w: 1390 }); lane(g, 810, 170, 'THE TAKE', TEAL, { x: 430, w: 1390 });
          // the score's silence, 15.0 s to the child's celesta at 17.68 s
          const sk = seg(t, T.silent, T.silent + 0.4);
          if (sk > 0) { g.save(); g.globalAlpha *= sk; g.fillStyle = 'rgba(209,74,68,0.12)'; g.fillRect(X(15.0), 606, X(17.68) - X(15.0), 158); g.restore(); }
          const red = i => t >= T.scrape && i >= (17.0 - 10) * 25 && i < (17.44 - 10) * 25 ? RED : TEAL;
          clipX(g, PX, X(rev), () => {
            MKC.wave(g, ENV.b2m.e, PX, 685, PW, 150, { from: i0, to: i1, color: MUS, floor: 0.1, n: 165 });
            MKC.wave(g, ENV.b2t.e, PX, 895, PW, 150, { from: i0, to: i1, color: red, floor: 0.1, n: 165 });
          });
          popChip(g, t, T.silent, 'SILENCE', 900, 548, { px: 52, color: RED });
          const k = seg(t, T.scrape, T.scrape + 0.35, 'outCubic');
          if (k > 0) { dashed(g, X(17.083), 470, 470 + 510 * k, RED, 1, 5); MKC.ring(g, X(17.2), 895, 62, 84, seg(t, T.scrape + 0.15, T.scrape + 0.6), { color: RED, lw: 8 }); }
          popChip(g, t, T.scrape, 'SCRAPE', X(17.083), 430, { px: 52, color: RED });
          // you, on the music lane: a finger up for the silence, a smile when the scrape lands alone
          const hush = t >= T.silent && t < T.scrape + 0.3;
          MKC.hero(c, { x: 1660, y: 598, s: 0.42, face: -1, pose: hush ? 'finger_up' : 'stand', mood: hush ? 'sober' : t < T.silent ? 'keen' : 'smile', look: [-1, 0.25], turn: 0.3 });
        } },
      { at: T.back, name: 'the theme across the whole film: back when he gives the gift away, the swell when he takes his seat', in: { type: 'cut' },
        push: { from: 1.0, to: 1.015, x: 960, y: 540 },
        draw(c) {
          MKC.bg(c, LILAC); const g = c.g, t = c.t, FL = 90.25, X = s => 110 + s / FL * 1700, LY = 800, LH = 140;
          MK.chip(g, 'THEME', 110, 742, { px: 48, color: GOLD, ink: DARK, align: 'left' });
          MKC.rr(g, 110, LY, 1700, LH, 16); MKC.fs(g, '#FFFDF8', 3.4);
          dashed(g, X(B2), LY - 10, LY + LH + 10, 'rgba(28,28,28,0.45)', 1, 3);
          [['0:00', 110, 'left'], ['0:45', X(B2), 'center'], ['1:30', 1810, 'right']].forEach(([s, x, al]) => MKC.text(g, s, x, 980, { px: 48, weight: 800, color: GREY, align: al }));
          // the swell: a hairpin opening from the moment he sits
          const sw = seg(t, T.swells, T.swells + 0.8, 'outCubic');
          if (sw > 0) { g.save(); g.beginPath(); g.moveTo(X(SWELL), LY + LH / 2); g.lineTo(X(SWELL) + 125 * sw, LY + LH / 2 - 50 * sw); g.lineTo(X(SWELL) + 125 * sw, LY + LH / 2 + 50 * sw); g.closePath();
            g.fillStyle = 'rgba(242,193,78,0.55)'; g.fill(); g.lineWidth = 4; g.strokeStyle = '#B88A1E'; g.stroke(); g.restore(); }
          const litOf = { first: 1, back: seg(t, T.comes, T.comes + 0.4), chair: seg(t, T.swells, T.swells + 0.4), window: 0 };
          for (const key in THEME) { const a = 0.3 + 0.7 * litOf[key];
            g.save(); g.globalAlpha *= a; laneNotes(g, THEME[key], X, LY, LH, 76, 89, GOLD, { bh: 9, minW: 10, ink: true }); g.restore(); }
          popChip(g, t, T.swells, 'SWELL', X(SWELL) + 120, 742, { px: 48, color: '#B88A1E', rise: true });
          // the two moments, as prints above the lane, joined to it
          const gk = seg(t, T.gives, T.gives + 0.35), sk = seg(t, T.seat, T.seat + 0.35);
          if (gk > 0) { dashed(g, X(35.5), 520, 520 + (LY - 530) * gk, DARK, 0.6, 4); MKC.still(g, 'd_giveback', X(35.5) - 300, 150, 600, 338, { frame: 'photo', k: gk }); }
          if (sk > 0) { dashed(g, X(SWELL), 520, 520 + (LY - 530) * sk, DARK, 0.6, 4); MKC.still(g, 'd_seated', 1210, 150, 600, 338, { frame: 'photo', k: sk }); }
          // you, on the theme's label: pleased when it comes back, a hand to the chest on the swell
          const sw2 = t >= T.swells;
          MKC.hero(c, { x: 250, y: 706, s: 0.42, face: 1, pose: sw2 ? 'hand_chest' : 'stand', mood: t < T.comes ? 'keen' : 'smile', look: [1, -0.2], turn: 0.3 });
        } },
    ],
  });
})();
