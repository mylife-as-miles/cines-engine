/* C04 · TWELVE REFERENCE SHEETS ("Before any footage" to "by hand")
   1. The corkboard fills with the twelve clean sheets on cream prints, a row a group, each row's name landing as the voice
      names it: characters, places, props. The chapter card opens it.
   2. The twelve as a grid of prints; GPT IMAGE 2.6; a coin drops on each print as the credit meter counts 2 to 24.
   3. The line-up as drawn: the officer's cap ringed and measured (0.87), his height (1.00), the target (0.75); a retake's
      price struck; the four figures cut out and pasted back to size on the clean sheet; 0 credits.
   4. The hall: the sheet's steps, counted 1 to 4 (not 5); the K04 prompt's "five broad steps" becomes "broad stone steps".
   5. The studio: "no more image generations" lands on the author's chair; the twelve sheets on the laptop lock. */
(function () {
  'use strict';
  const S = 'out/media/omc/sheets/', B = 'out/media/omc/c04_05/';
  const ROWS = [
    ['4 CHARACTERS', ['C00_lineup', 'C01_gingerbread_sheet', 'C02_reindeer-officers_sheet', 'C03_reindeer-child_sheet']],
    ['4 PLACES', ['E01_village-side-street', 'E02_bakery-window', 'E03_gate-and-hall-exterior', 'E04_banquet-hall-interior']],
    ['4 PROPS', ['P01_platter-and-picture-card', 'P02_red-gift', 'P03_chair', 'P04_cookies-and-bite']],
  ];
  const IDS = [].concat(...ROWS.map(r => r[1]));
  const media = {}; for (const id of IDS) media['omc_s_' + id] = S + id + '.jpg';
  // stills cut by tools/media/c04_05.sh: the line-up as drawn and as fixed, its four figures cut out, the hall's sheet
  Object.assign(media, { b_lineup_drawn: B + 'lineup_drawn.jpg', b_lineup_clean: B + 'lineup_clean.jpg', b_e03_full: B + 'e03_full.jpg',
    b_fig_officer: B + 'fig_officer.png', b_fig_gb: B + 'fig_gb.png', b_fig_child: B + 'fig_child.png', b_fig_father: B + 'fig_father.png' });
  MK.add(media);
  const { W } = FILM.from(FILM.W('Before any footage'));
  const { seg, lerp, clamp } = FILM;
  const T = { open: W('Before any footage'), twelve: W('twelve reference sheets'), chars: W('Four characters'), places: W('four places'), props: W('four props'),
    each: W('Each one made'), gpt: W('GPT Image'), two: W('two credits'), credits: W('credits'), t24: W('Twenty-four'),
    lineup: W('The line-up came back'), lineupW: W('line-up'), cap: W("officer's cap"), n087: W('nought point eight seven'), height: W('his height'),
    quarters: W('three quarters'), retake: W('retake'), cut: W('cut out'), pasted: W('pasted back'), size: W('to size'), free: W('Free'),
    hall: W('The hall came back'), hallW: W('hall'), steps4: W('four steps'), five: W('five'), prompts: W('the prompts stopped'), stopped: W('stopped counting'),
    stepsW: W('steps', { after: W('counting') }),
    osita: W('Then Osita called it'), named: W('Osita'), nomore: W('no more image generations'), gens: W('generations'), fix: W('Every fix'), hand: W('by hand') };
  T.size = W('size', { after: T.pasted }); T.all12 = W('twelve', { after: T.t24 });   // "back to size": the word itself
  const ROW_AT = [T.chars, T.places, T.props];
  const RED = '#D9443B', TEAL = MK.C.TEAL, ORANGE = MK.C.ORANGE, INK = MKB.INK, FONT = MKB.FONT;
  // the board (screen space) and its prints: four across, a chip above each row
  const BX = 120, BY = 66, BW = 1680, BH = 940, PW = 300, PH = 170, GAPX = 60, ROWH = 300;
  const PX0 = BX + (BW - (4 * PW + 3 * GAPX)) / 2;        // the first print's left edge (screen)
  const rowTop = r => BY + 28 + r * ROWH;                 // a row: its chip (centre at +34), then its prints from +100

  // ---------------------------------------------------------------- small pieces (this chapter's own)
  function fadeIn(g, k, fn) { if (k <= 0) return; g.save(); g.globalAlpha *= Math.min(1, k); fn(); g.restore(); }
  function txt(g, s, x, y, o) { MKB.text(g, s, x, y, Object.assign({ weight: 900, color: INK }, o)); }
  // a coin with its price on it (48 px), dropping in by k
  function coin(g, x, y, k, label) {
    if (k <= 0) return; const e = FILM.ease.outBack(clamp(k, 0, 1), 2.2);
    g.save(); g.globalAlpha *= Math.min(1, k * 3); g.translate(x, y - (1 - Math.min(1, k * 1.4)) * 60); g.scale(0.6 + 0.4 * e, 0.6 + 0.4 * e);
    g.beginPath(); g.arc(0, 0, 40, 0, 7); MKB.ink(g, '#F2C14E', 4.6); g.beginPath(); g.arc(0, 0, 29, 0, 7); g.lineWidth = 3; g.strokeStyle = '#C98F22'; g.stroke();
    txt(g, label, 0, 3, { px: 48, color: '#5A3A10' }); g.restore();
  }
  // a dashed line (screen space)
  function dash(g, x0, y0, x1, y1, col, lw, off) {
    g.save(); g.setLineDash([22, 14]); g.lineDashOffset = off || 0; g.lineCap = 'round';
    g.beginPath(); g.moveTo(x0, y0); g.lineTo(x1, y1); g.lineWidth = lw + 6; g.strokeStyle = 'rgba(255,255,255,0.85)'; g.stroke();
    g.lineWidth = lw; g.strokeStyle = col; g.stroke(); g.restore();
  }
  // a measuring bar: a vertical rule with end ticks, drawn up from (x, y0) to y1 by k
  function bar(g, x, y0, y1, k, col) {
    if (k <= 0) return; const y = lerp(y0, y1, clamp(k, 0, 1));
    g.save(); g.lineCap = 'round';
    for (const [lw, c] of [[16, INK], [9, col]]) { g.lineWidth = lw; g.strokeStyle = c; g.beginPath(); g.moveTo(x, y0); g.lineTo(x, y); g.moveTo(x - 22, y0); g.lineTo(x + 22, y0); if (k >= 1) { g.moveTo(x - 22, y1); g.lineTo(x + 22, y1); } g.stroke(); }
    g.restore();
  }
  // words laid out with wrapping; each word {t, a, strike, ins, color}: a fades it in, strike (0..1) draws a red line through
  // it, ins (0..1) grows an inserted word into the line (teal, underlined)
  function prose(g, words, x, y, w, o) {
    o = o || {}; const px = o.px || 48, lh = o.lh || Math.round(px * 1.36);
    g.save(); g.font = (o.weight || 700) + ' ' + px + 'px ' + FONT; g.textBaseline = 'middle'; g.textAlign = 'left';
    const sp = g.measureText(' ').width; let cx = x, cy = y + lh / 2; const out = [];
    for (const wd of words) {
      const ins = wd.ins == null ? 1 : clamp(wd.ins, 0, 1); if (ins <= 0) continue;
      const ww = g.measureText(wd.t).width * ins; if (cx > x && cx + ww > x + w) { cx = x; cy += lh; }
      out.push({ wd, x: cx, y: cy, w: ww, ins }); cx += ww + sp * ins;
    }
    for (const b of out) {
      const wd = b.wd; g.save(); g.globalAlpha *= (wd.a == null ? 1 : clamp(wd.a, 0, 1)) * (wd.ins == null ? 1 : clamp(b.ins * 1.5 - 0.4, 0, 1));
      g.fillStyle = wd.color || '#2D3340'; g.save(); g.translate(b.x, b.y); g.scale(b.ins, 1); g.fillText(wd.t, 0, 0); g.restore();
      if (wd.ins != null) { g.lineWidth = 6; g.strokeStyle = wd.color || TEAL; g.lineCap = 'round'; g.beginPath(); g.moveTo(b.x, b.y + px * 0.56); g.lineTo(b.x + b.w, b.y + px * 0.56); g.stroke(); }
      if (wd.strike > 0) { const k = clamp(wd.strike, 0, 1); g.lineWidth = 8; g.strokeStyle = RED; g.lineCap = 'round'; g.beginPath(); g.moveTo(b.x - 6, b.y + 2); g.lineTo(b.x - 6 + (b.w + 12) * k, b.y - 4 * k); g.stroke(); }
      g.restore();
    }
    g.restore(); return out;
  }

  // ---------------------------------------------------------------- shot 2: the grid and the meter
  const GW = 270, GH = 153, GGX = 34, GGY = 46, GX0 = 96, GY0 = 300;
  const gridXY = i => [GX0 + (i % 4) * (GW + GGX), GY0 + Math.floor(i / 4) * (GH + GGY)];
  const COUNT0 = T.two, COUNT1 = Math.max(T.t24 + 0.04, T.two + 1.2);   // the twelfth coin drops as "Twenty-four" is said
  const coinAt = i => COUNT0 + (COUNT1 - COUNT0) * i / 11;
  const MX = 1338, MY = 300, MW = 470, MH = 230;

  // ---------------------------------------------------------------- shot 3: the line-up (source px: the 2688 x 1520 sheets)
  const LX = 100, LY = 170, LW = 1300, LS = LW / 2688, LH = 1520 * LS;
  const L = (px, py) => [LX + px * LS, LY + py * LS];
  // each figure's box on the clean sheet (C, where its cut-out was cut, padded 12 px) and as drawn (D, before the fix)
  const FIG = [
    { key: 'b_fig_officer', C: [200, 556, 568, 1339], D: [198, 308, 662, 1295], pw: 393, ph: 808, target: '0.75', col: ORANGE },
    { key: 'b_fig_gb', C: [770, 430, 1284, 1343], D: [792, 305, 1350, 1296], pw: 539, ph: 938, target: '1.00', col: TEAL },
    { key: 'b_fig_child', C: [1484, 888, 1775, 1338], D: [1479, 690, 1866, 1294], pw: 316, ph: 475, target: '0.45', col: TEAL },
    { key: 'b_fig_father', C: [1975, 448, 2489, 1341], D: [1897, 199, 2527, 1296], pw: 539, ph: 918, target: '0.80', col: TEAL },
  ];
  // the cut-out's rect (screen) at paste progress u: 0 where it stood as drawn (scaled up to the drawn size), 1 on the clean sheet
  function figRect(F, u) {
    const [cx0, cy0, cx1, cy1] = F.C, [dx0, dy0, dx1, dy1] = F.D;
    const f = lerp((dy1 - dy0) / (cy1 - cy0), 1, u), bx = lerp((dx0 + dx1) / 2, (cx0 + cx1) / 2, u), by = lerp(dy1, cy1, u);
    const left = bx - f * ((cx0 + cx1) / 2 - (cx0 - 12)), top = by - f * (cy1 - (cy0 - 12));
    return [LX + left * LS, LY + top * LS, F.pw * f * LS, F.ph * f * LS];
  }
  // as drawn: the ground under the soles at y 1275, Gingerbread 969 px tall, the officer's cap at y 433 (0.87); as fixed: the
  // ground at 1330 and Gingerbread 900 px (the cap at three quarters, y 655)
  const DRAWN = { base: 1275, H: 969 }, CLEAN = { base: 1330, H: 900 };

  // ---------------------------------------------------------------- shot 4: the hall's steps (E03, source px)
  const CROP = [1180 / 2688, 640 / 1520, 830 / 2688, 469 / 1520];
  const STEPS = [[1250, 1040], [1345, 1005], [1397, 976], [1450, 949]];   // each riser's left end, bottom step first
  const HW = 1160, HH = HW * 1520 / 2688, HY = 190;
  const OLD = '…its wide doors open and pouring warm light at the top of five broad steps, a wreath above them.';

  // ---------------------------------------------------------------- shot 5: the studio
  function miniGrid(q, r, lock) {   // the twelve sheets on the laptop, three rows of four
    const pad = 16, gw = (r.w - 2 * pad - 3 * 10) / 4, gh = (r.h - 2 * pad - 2 * 10) / 3;
    q.fillStyle = '#E9E4DA'; q.fillRect(r.x, r.y, r.w, r.h);
    IDS.forEach((id, i) => { const x = r.x + pad + (i % 4) * (gw + 10), y = r.y + pad + Math.floor(i / 4) * (gh + 10); MK.drawImg(q, MK.img['omc_s_' + id], x, y, gw, gh, 'cover'); q.lineWidth = 2; q.strokeStyle = INK; q.strokeRect(x, y, gw, gh); });
    if (lock > 0) { q.fillStyle = 'rgba(20,24,32,' + 0.35 * Math.min(1, lock) + ')'; q.fillRect(r.x, r.y, r.w, r.h); MKB.padlock(q, r.x + r.w / 2, r.y + r.h / 2 - 16, 1.1, seg(lock, 0.35, 1, 'outBack'), Math.min(1, lock * 3)); }
  }

  FILM.seq({
    id: 'C04', title: 'Twelve reference sheets', chapter: 'Twelve reference sheets', from: T.open,
    sound(Snd) {
      Snd.cue('card_land_1', T.chars, { x: 700 }); Snd.cue('card_land_2', T.places, { x: 960 }); Snd.cue('card_land_3', T.props, { x: 1200 });
      Snd.cue('counter_ticks', COUNT0 + 0.05, { x: MX + MW / 2 });
      Snd.cue('paper_tear', T.cut + 0.05, { x: 700 });
      STEPS.forEach((_, i) => Snd.cue('step_' + (1 + i), T.steps4 + 0.12 + 0.16 * i, { x: 500 + 90 * i }));
      Snd.cue('pen_cross', T.stopped + 0.1, { x: 1560 });
      Snd.cue('card_land', T.nomore + 0.2, { x: 1330 });
    },
    shots: [
      { at: T.open, name: 'the corkboard fills with the twelve sheets, a row a group, each named as the voice names it', in: 'wipe', push: { from: 1.0, to: 1.04, x: 960, y: 540 },
        draw(c) {
          const t = c.t, g = c.g;
          MKB.bg(c, '#BFD9D6');
          const items = [];
          ROWS.forEach(([, ids], r) => ids.forEach((id, i) => {
            // all twelve pin in as "twelve reference sheets" is said, a beat apart, places and props a little later
            const at = T.twelve + 0.15 * (r * 4 + i);
            items.push({ img: 'omc_s_' + id, x: PX0 - BX + i * (PW + GAPX), y: rowTop(r) + 100 - BY, w: PW, h: PH, rot: [-1.2, 0.8, -0.6, 1.1][(i + r) % 4], k: seg(t, at, at + 0.3), pin: ['#D14A44', '#3A8594', '#EC9547'][r] });
          }));
          MK.cork(g, BX, BY, BW, BH, { items: items.filter(it => it.k > 0) });
          ROWS.forEach(([label], r) => {
            const k = seg(t, ROW_AT[r], ROW_AT[r] + 0.3); if (k <= 0) return;
            g.save(); g.globalAlpha *= Math.min(1, k * 3);
            MK.chip(g, label, PX0 - 10, rowTop(r) + 34, { px: 48, align: 'left', color: ['#D14A44', MK.C.TEAL, MK.C.ORANGE][r] });
            g.restore();
          });
          STAGE.chapterCard(c, T.open + 0.05, T.open + 1.9, 'Twelve reference sheets');
        } },
      { at: T.each, name: 'the twelve as prints; GPT IMAGE 2.6; a 2-credit coin drops on each print as the meter counts to 24; you watch the meter', in: 'cut', push: { from: 1.0, to: 1.03, x: 900, y: 560 },
        draw(c) {
          const t = c.t, g = c.g;
          MKB.bg(c, '#D3E5E2');
          IDS.forEach((id, i) => { const [x, y] = gridXY(i), at = T.each + 0.05 * i, k = seg(t, at, at + 0.35, 'outCubic');
            MKB.photo(g, 'omc_s_' + id, x, y + (1 - k) * 40, GW, GH, { a: Math.min(1, k * 2), rot: [-0.8, 0.6, -0.4, 0.9][(i + Math.floor(i / 4)) % 4] }); });
          // the model: named as the voice names it
          fadeIn(g, seg(t, T.gpt, T.gpt + 0.3) * 1, () => MK.chip(g, 'GPT IMAGE 2.6', GX0 + (4 * GW + 3 * GGX) / 2, 196 + (1 - seg(t, T.gpt, T.gpt + 0.3, 'outCubic')) * 24, { px: 56, color: '#2B2F36' }));
          // the meter and its coins: one coin, 2 credits, on each sheet in turn
          const mk = seg(t, T.credits, T.credits + 0.35, 'outBack');
          let n = 0; IDS.forEach((_, i) => { if (t >= coinAt(i)) n = i + 1; });
          if (mk > 0) {
            g.save(); g.globalAlpha *= Math.min(1, mk * 2); g.translate(MX + MW / 2, MY + MH / 2); g.scale(0.85 + 0.15 * mk, 0.85 + 0.15 * mk); g.translate(-MX - MW / 2, -MY - MH / 2);
            MKB.meter(g, MX, MY, MW, String(2 * n), { label: '', h: MH, px: 120, color: n === 12 ? '#FFD04A' : '#7CE38B' });
            txt(g, 'CREDITS', MX + 30, MY + 40, { px: 48, color: '#C9D1DC', align: 'left' });
            g.restore();
          }
          IDS.forEach((_, i) => { const [x, y] = gridXY(i); coin(g, x + GW - 22, y + 26, seg(t, coinAt(i), coinAt(i) + 0.3), '2'); });
          // 12 x 2, as "twelve" is said
          fadeIn(g, seg(t, T.all12, T.all12 + 0.3), () => MK.chip(g, '12 SHEETS × 2', MX + MW / 2, MY - 64, { px: 48, color: TEAL }));
          const look = t < T.two ? [-1, -0.2] : [-0.6, -0.9];
          MKC.hero(c, { x: 1640, y: 1012, s: 0.5, face: -1, mood: t < T.t24 ? 'keen' : 'smile', look, turn: 0.3, nod: FILM.nod(t, [T.t24 + 0.3]) * 0.4, blinks: [T.each + 1.6, T.gpt + 1.9, T.all12 + 0.6] });
        } },
      { at: T.lineup, name: 'the line-up as drawn: the cap ringed, 0.87 against his 1.00, the 0.75 line; a retake\'s 2 credits struck; the figures cut out and pasted back to size on the clean sheet; 0 credits', in: 'cut', push: { from: 1.0, to: 1.025, x: 760, y: 540 },
        draw(c) {
          const t = c.t, g = c.g;
          MKB.bg(c, '#D3E5E2');
          const lift = seg(t, T.cut + 0.25, T.cut + 0.55, 'outCubic'), u = seg(t, T.pasted, T.pasted + 0.8, 'inOutCubic');
          const drawnA = 1 - seg(t, T.cut + 0.3, T.cut + 0.6), cleanK = seg(t, T.size + 0.45, T.size + 0.75), figsOn = t >= T.cut + 0.25 && cleanK < 1;
          // the print: the clean sheet underneath, blank paper over it until the paste is done, the drawn sheet on top until the cut
          MKB.photo(g, 'b_lineup_clean', LX, LY, LW, LH, {});
          if (cleanK < 1) { g.save(); g.globalAlpha *= 1 - cleanK; g.fillStyle = 'rgb(214,202,188)'; g.fillRect(LX, LY, LW, LH); g.restore(); }
          if (drawnA > 0) MKB.photo(g, 'b_lineup_drawn', LX, LY, LW, LH, { a: drawnA, shadow: false });
          fadeIn(g, seg(t, T.lineupW, T.lineupW + 0.3), () => MK.chip(g, 'C00 LINE-UP', 1630, 250, { px: 48, color: '#2B2F36' }));
          // the measures (as drawn), gone with the cut
          const mA = 1 - seg(t, T.cut, T.cut + 0.3);
          if (mA > 0) {
            g.save(); g.globalAlpha *= mA;
            const capP = L(434, 511); MKC.ring(g, capP[0], capP[1], 96, 54, seg(t, T.cap, T.cap + 0.5), { color: '#FFD04A', lw: 9 });
            const [ox, oy0] = L(727, DRAWN.base), [, oy1] = L(727, 433), k87 = seg(t, T.n087, T.n087 + 0.5, 'outCubic');
            bar(g, ox, oy0, oy1, k87, RED); fadeIn(g, seg(t, T.n087 + 0.3, T.n087 + 0.5), () => MK.chip(g, '0.87', ox, oy1 - 50, { px: 48, color: RED }));
            const [gx, gy0] = L(1378, DRAWN.base), [, gy1] = L(1378, DRAWN.base - DRAWN.H), k100 = seg(t, T.height, T.height + 0.5, 'outCubic');
            bar(g, gx, gy0, gy1, k100, TEAL); fadeIn(g, seg(t, T.height + 0.3, T.height + 0.5), () => MK.chip(g, '1.00', gx, gy1 - 50, { px: 48, color: TEAL }));
            g.restore();
          }
          // three quarters: a dashed line across the sheet; after the paste it sits on the clean sheet's three-quarter mark
          const kq = seg(t, T.quarters, T.quarters + 0.6, 'outCubic');
          if (kq > 0) {
            const yq = L(0, lerp(DRAWN.base - 0.75 * DRAWN.H, CLEAN.base - 0.75 * CLEAN.H, u))[1], x0 = LX + 14, x1 = lerp(x0, 1410, kq);
            dash(g, x0, yq, x1, yq, ORANGE, 7, -t * 40);
            fadeIn(g, seg(t, T.quarters + 0.4, T.quarters + 0.6), () => MK.chip(g, '0.75', 1424, yq, { px: 48, color: ORANGE, align: 'left' }));
          }
          // the cut: dashed lines march round each figure as drawn
          const kc = seg(t, T.cut, T.cut + 0.35) * (1 - lift);
          if (kc > 0) FIG.forEach(F => { const [a, b] = L(F.D[0] - 8, F.D[1] - 8), [cc, d] = L(F.D[2] + 8, F.D[3] + 4);
            g.save(); g.globalAlpha *= Math.min(1, kc * 2); g.setLineDash([16, 12]); g.lineDashOffset = -t * 60; g.lineWidth = 5; g.strokeStyle = INK; MKB.rr(g, a, b, cc - a, d - b, 18); g.stroke(); g.restore(); });
          // the cut-outs: lifted off the drawn sheet, flown to their clean places and sizes, landed; then the clean sheet itself
          if (figsOn) FIG.forEach((F, i) => {
            const ui = seg(u, i * 0.08, 0.76 + i * 0.08, 'inOutCubic'), [x, y, w, h] = figRect(F, ui), up = (lift * (1 - ui) * 14 + Math.sin(Math.PI * ui) * 46);
            g.save(); g.globalAlpha *= 1 - cleanK;
            if (up > 1) { g.save(); g.globalAlpha *= 0.22 * Math.min(1, up / 14); g.filter = 'brightness(0)'; g.drawImage(MK.img[F.key] || new Image(), x + 10, y + 12, w, h); g.restore(); }
            if (MK.img[F.key]) g.drawImage(MK.img[F.key], x, y - up, w, h);
            g.restore();
          });
          // to size: each figure's mark under the sheet
          FIG.forEach((F, i) => { const at = T.size + 0.08 * i, [x] = L((F.C[0] + F.C[2]) / 2, 0);
            fadeIn(g, seg(t, at, at + 0.25), () => MK.chip(g, F.target, x, LY + LH + 58 + (1 - seg(t, at, at + 0.25, 'outCubic')) * 20, { px: 48, color: F.col })); });
          // the price of a retake, struck; then free
          const rk = seg(t, T.retake, T.retake + 0.35, 'outBack');
          if (rk > 0) MKB.tag(g, 1640, 650, 1, '2 credits', 'retake', { a: Math.min(1, rk * 2), rot: -3 + 3 * rk, strike: seg(t, T.retake + 0.4, T.retake + 0.75), color: '#FFF1B8' });
          const fk = seg(t, T.free, T.free + 0.35, 'outBack');
          if (fk > 0) MKB.tag(g, 1640, 860, 1, '0 credits', null, { a: Math.min(1, fk * 2), rot: 3 - 3 * fk, color: '#9FE0A8' });
        } },
      { at: T.hall, name: 'the hall\'s sheet; in to its steps, counted 1 to 4, a 5 crossed out; the K04 prompt: "five broad steps" struck, "stone" written in', in: 'cut', push: { from: 1.0, to: 1.03, x: 960, y: 560 },
        draw(c) {
          const t = c.t, g = c.g;
          MKB.bg(c, '#D3E5E2');
          const slide = seg(t, T.prompts, T.prompts + 0.55, 'inOutCubic'), HX = lerp(380, 90, slide);
          const z = seg(t, T.hall + 0.5, T.steps4 - 0.05, 'inOutCubic'), crop = [0, 0, 1, 1].map((v, i) => lerp(v, CROP[i], z));
          MKB.photo(g, 'b_e03_full', HX, HY, HW, HH, { crop });
          fadeIn(g, seg(t, T.hallW, T.hallW + 0.3), () => MK.chip(g, 'E03 GATE AND HALL', HX, HY - 66, { px: 48, color: '#2B2F36', align: 'left' }));
          // a step's place on the screen (the crop at its full zoom)
          const P = (sx, sy) => [HX + (sx / 2688 - CROP[0]) / CROP[2] * HW, HY + (sy / 1520 - CROP[1]) / CROP[3] * HH];
          if (z >= 1) {
            STEPS.forEach(([sx, sy], i) => { const at = T.steps4 + 0.12 + 0.16 * i, p = FILM.pop(t, at, 0.3); if (!p.on) return; const [x, y] = P(sx - 30, sy);
              g.save(); g.globalAlpha *= p.a; g.translate(x, y); g.scale(p.s, p.s); g.beginPath(); g.arc(0, 0, 36, 0, 7); MKB.ink(g, TEAL, 4.6); txt(g, String(i + 1), 0, 3, { px: 48, color: '#FFFFFF' }); g.restore(); });
            // the fifth that isn't there: a ghost badge one step up, crossed out
            const k5 = seg(t, T.five, T.five + 0.3); if (k5 > 0) { const [x, y] = P(1503 - 30, 922 - 20);
              g.save(); g.globalAlpha *= Math.min(1, k5 * 2); g.setLineDash([10, 8]); g.beginPath(); g.arc(x, y, 36, 0, 7); g.fillStyle = 'rgba(255,255,255,0.7)'; g.fill(); g.lineWidth = 4.6; g.strokeStyle = INK; g.stroke(); g.setLineDash([]);
              txt(g, '5', x, y + 3, { px: 48, color: '#8A8F99' }); g.restore();
              const ks = seg(t, T.five + 0.15, T.five + 0.4, 'outCubic'); if (ks > 0) { g.save(); g.lineCap = 'round';   // struck through, the 5 still readable
                for (const [lw, col] of [[15, INK], [9, RED]]) { g.lineWidth = lw; g.strokeStyle = col; g.beginPath(); g.moveTo(x - 40, y + 40); g.lineTo(x - 40 + 80 * ks, y + 40 - 80 * ks); g.stroke(); } g.restore(); } }
          }
          // the prompt's words: "five" struck as the prompts stop counting, "stone" written in
          const pk = seg(t, T.prompts + 0.1, T.prompts + 0.6, 'outCubic');
          if (pk > 0) {
            const PXp = 1290 + (1 - pk) * 700, PYp = 240, PWp = 560, PHp = 560;
            g.save(); g.globalAlpha *= Math.min(1, pk * 2);
            MKC.page(g, PXp, PYp, PWp, PHp, { title: 'K04 · WANTED', titlePx: 64, titleColor: '#4A3B52', rows: [] });
            const words = OLD.split(' ').map(w => ({ t: w }));
            const i5 = words.findIndex(w => w.t === 'five'); words[i5].strike = seg(t, T.stopped, T.stopped + 0.45); words[i5].color = '#9AA0AA';
            words.splice(i5 + 2, 0, { t: 'stone', ins: seg(t, T.stepsW, T.stepsW + 0.4, 'outCubic'), color: TEAL });
            prose(g, words, PXp + 40, PYp + 130, PWp - 80, { px: 48 });
            g.restore();
          }
        } },
      { at: T.osita, name: 'the studio: the twelve sheets on the laptop; "no more image generations" lands on the author\'s chair and the sheets lock; you look to the chair, then nod', in: 'cut', push: { from: 1.0, to: 1.03, x: 960, y: 600 },
        draw(c) {
          const t = c.t, g = c.g;
          const ck = seg(t, T.nomore, T.nomore + 0.5, 'outCubic'), lock = seg(t, T.gens + 0.2, T.gens + 0.8);
          const A = MK.studio(c, { desk: true, laptop: { screen: (q, r) => miniGrid(q, r, lock) }, chair: true,
            onChair: (q, ch) => {
              if (ck <= 0) return; const s = ch.s;
              q.save(); q.globalAlpha *= Math.min(1, ck * 2); q.translate(ch.seat[0], ch.seat[1] + 4 * s - (1 - ck) * 260 * s); q.rotate(-0.07 + 0.05 * ck); q.scale(s, s);
              MKD.card(q, -230, -196, 460, 196, { r: 8, fill: '#FFF6E2' });
              MKD.text(q, 'NO MORE IMAGE', 0, -136, { px: 50, weight: 900, align: 'center', maxW: 420, color: RED });
              MKD.text(q, 'GENERATIONS', 0, -72, { px: 50, weight: 900, align: 'center', maxW: 420, color: RED });
              q.restore();
            } });
          fadeIn(g, seg(t, T.fix, T.fix + 0.35), () => MK.chip(g, '12 SHEETS · FINAL', 560, 846 + (1 - seg(t, T.fix, T.fix + 0.35, 'outCubic')) * 24, { px: 48, color: '#2B2F36' }));
          const look = t < T.named ? [-1, -0.1] : t < T.fix ? [-1, 0.35] : [-1, -0.05];
          MKC.hero(c, { x: A.hero.x, y: A.hero.y, s: A.hero.s, face: -1, mood: t < T.nomore ? 'keen' : t < T.hand ? 'sober' : 'smile', look, turn: 0.35,
            nod: FILM.nod(t, [T.fix + 0.2, T.hand + 0.1]) * 0.5, blinks: [T.osita + 1.2, T.nomore + 1.1, T.hand + 0.6] });
        } },
    ],
  });
})();
