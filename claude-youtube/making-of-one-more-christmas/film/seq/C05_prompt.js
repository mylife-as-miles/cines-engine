/* C05 · THE PROMPT ("Each beat gets one prompt" to "the pink wash")
   1. The studio: two prompts come up on the laptop, K04 for beat 1 and K05 for beat 2; the chapter card opens it.
   2. K04's fifteen sections in their order, a highlight running down them to the last, FINAL STATE.
   3. ANIMATION LOCKS, the prompt's own words, lit as the voice says them; the same rings on Gingerbread's sheet (C01).
   4. The nine sheets K04 attaches, in order, each as its @Image number; the Reference use line, take lit and never lit.
   5. The nine cut times on a 45 s bar, adding up to the take's length.
   6. CONTINUITY LOCKS [NEGATIVE], the fifteen faults by name: the scowl (with the sheet that scowled), the pink wash (with
      the trailer frame). (The voiced clauses 'ending with every cut and its time' and 'a fourth button' were cut from the
      narration as untrue; see design/script_src.py.) */
(function () {
  'use strict';
  const S = 'out/media/omc/sheets/', B = 'out/media/omc/c04_05/';
  // the nine sheets in K04's order (its "Attach in CapCut Video Studio, in this order" list): @Image 1 to 9
  const NINE = ['C01_gingerbread_sheet', 'C02_reindeer-officers_sheet', 'C03_reindeer-child_sheet', 'C00_lineup', 'E01_village-side-street',
    'E02_bakery-window', 'E03_gate-and-hall-exterior', 'P04_cookies-and-bite', 'P02_red-gift'];
  const media = {}; for (const id of NINE) media['omc_s_' + id] = S + id + '.jpg';
  Object.assign(media, { b_c01_front: B + 'c01_front.jpg', b_c02_scowl: B + 'c02_scowl.jpg', b_trailer_pink: B + 'trailer_pink.jpg' });
  MK.add(media);
  const { W } = FILM.from(FILM.W('Each beat gets one prompt'));
  const { seg, lerp, clamp } = FILM;
  const T = { open: W('Each beat gets one prompt'), beat: W('beat'), prompt: W('prompt'), director: W("director's shot sheet"),
    fifteen: W('Fifteen sections'), sections: W('sections'), order: W('same order'),
    locks: W('The locks'), locksW: W('locks'), exactly: W('Exactly three buttons'), fingers: W('No fingers'), toes: W('No toes'), mouths: W('Mouths stay closed'),
    nine: W('Nine sheets'), numbered: W('numbered'), images: W('images'), oneLine: W('one line'), take: W('take the designs'), never: W('never the layout'),
    cutTimes: W('The cut times'), addUp: W('add up'), exact: W('exact length'),
    fault: W('And every fault'), negatives: W('negatives'), scowl: W('scowl'), pink: W('pink wash') };
  T.takeW = W('take', { after: T.exact }); T.cutW = W('cut', { after: T.cutTimes - 0.01 });
  const RED = '#D9443B', TEAL = MK.C.TEAL, ORANGE = MK.C.ORANGE, PLUM = '#4A3B52', INK = MKB.INK, FONT = MKB.FONT, MONO = MKB.MONO;

  // ---------------------------------------------------------------- small pieces (this chapter's own)
  function fadeIn(g, k, fn) { if (k <= 0) return; g.save(); g.globalAlpha *= Math.min(1, k); fn(); g.restore(); }
  function txt(g, s, x, y, o) { MKB.text(g, s, x, y, Object.assign({ weight: 900, color: INK }, o)); }
  function paper(g, x, y, w, h, o) {   // a sheet of paper (a drop shadow, a cream face, an ink line); o.band: a title band
    o = o || {}; g.save(); MKB.rr(g, x + 14, y + 16, w, h, 18); g.fillStyle = 'rgba(28,28,28,0.18)'; g.fill(); MKB.rr(g, x, y, w, h, 18); MKB.ink(g, o.fill || '#FFFFFF', 4.6);
    if (o.band) { g.save(); MKB.rr(g, x, y, w, h, 18); g.clip(); g.fillStyle = o.bandColor || PLUM; g.fillRect(x, y, w, o.bandH || 110); g.restore();
      g.beginPath(); g.moveTo(x, y + (o.bandH || 110)); g.lineTo(x + w, y + (o.bandH || 110)); g.lineWidth = 3.4; g.strokeStyle = INK; g.stroke();
      txt(g, o.band, x + 40, y + (o.bandH || 110) / 2 + 3, { px: 64, color: '#FFFFFF', align: 'left' }); }
    g.restore();
  }
  // words laid out with wrapping: each {t, a (fade), lit (0..1 a marker behind), litColor, color, weight}; a marker joins the
  // next word when that one is lit too and on the same line
  function prose(g, words, x, y, w, o) {
    o = o || {}; const px = o.px || 48, lh = o.lh || Math.round(px * 1.36), font = (o.mono ? MONO : FONT);
    g.save(); g.textBaseline = 'middle'; g.textAlign = 'left';
    const fontOf = (wd, lay) => ((lay && wd.lw) || wd.weight || o.weight || 700) + ' ' + px + 'px ' + font;
    g.font = fontOf({}); const sp = g.measureText(' ').width; let cx = x, cy = y + lh / 2; const out = [];
    for (const wd of words) { g.font = fontOf(wd, true); const ww = g.measureText(wd.t).width; if (cx > x && cx + ww > x + w) { cx = x; cy += lh; } out.push({ wd, x: cx, y: cy, w: ww }); cx += ww + sp; }
    out.forEach((b, i) => { const k = b.wd.lit || 0; if (k <= 0) return; const nx = out[i + 1], join = nx && nx.y === b.y && (nx.wd.lit || 0) > 0 && nx.wd.litColor === b.wd.litColor;
      const ww = k >= 1 ? (join ? nx.x - b.x : b.w) : b.w * k;
      g.save(); g.globalAlpha *= Math.min(1, k * 3); MKB.rr(g, b.x - 8, b.y - lh / 2 + 5, ww + 16, lh - 10, 10); g.fillStyle = b.wd.litColor || '#FFE3B8'; g.fill(); g.restore(); });
    for (const b of out) { const a = b.wd.a == null ? 1 : clamp(b.wd.a, 0, 1); if (a <= 0) continue; g.save(); g.globalAlpha *= a; g.font = fontOf(b.wd); g.fillStyle = b.wd.color || '#2D3340'; g.fillText(b.wd.t, b.x, b.y); g.restore(); }
    g.restore(); return out;
  }
  // a span of words lit one after another as k runs 0..1 (a marker sweeping along); ink: the lit words' colour (the weight
  // stays, so nothing reflows)
  function litSpan(ws, i0, i1, k, color, ink) { const n = i1 - i0 + 1; for (let i = i0; i <= i1; i++) { const w = ws[i]; w.lit = clamp(k * n - (i - i0), 0, 1); w.litColor = color; if (ink && w.lit > 0) w.color = ink; } }
  const words = (s, at, dur) => { const ws = s.split(' '); return ws.map((t, i) => ({ t, at: at + dur * i / ws.length })); };
  const LIT_GO = '#BFEBC6', LIT_NO = '#FFC9C2', LIT = '#FFE3B8';

  // ---------------------------------------------------------------- 1. the studio's laptop: the two prompts
  function promptPage(q, x, y, w, h, name, k, t) {   // a prompt as a page on the screen: its name on a band, then a shot sheet's rows
    if (k <= 0) return; const e = FILM.ease.outBack(clamp(k, 0, 1), 1.6);
    q.save(); q.globalAlpha *= Math.min(1, k * 3); q.translate(x + w / 2, y + h); q.scale(0.7 + 0.3 * e, 0.7 + 0.3 * e); q.translate(-x - w / 2, -y - h);
    MKB.rr(q, x, y, w, h, 10); MKB.ink(q, '#FFFFFF', 3.4);
    q.save(); MKB.rr(q, x, y, w, h, 10); q.clip(); q.fillStyle = PLUM; q.fillRect(x, y, w, 84); q.restore();
    txt(q, name, x + w / 2, y + 45, { px: 56, color: '#FFFFFF' });
    for (let i = 0; i < 6; i++) { const ry = y + 112 + i * 34; q.fillStyle = ORANGE; MKB.rr(q, x + 18, ry, 46, 16, 5); q.fill(); q.fillStyle = '#C9CDD4'; MKB.rr(q, x + 74, ry, w - 96 - (i % 3) * 30, 16, 5); q.fill(); }
    q.restore();
  }

  // ---------------------------------------------------------------- 2. the fifteen sections (K04's ## headings, in order)
  const SECTIONS = ['ONE MORE CHRISTMAS — BEAT 1 · WANTED …', 'SCENE INTENT', 'GLOBAL LOCKS', 'COLOUR KEY', 'VOICE DNA (immutable)', 'AUDIO DESIGN',
    'OPENING LAYOUT', 'CUT-BY-CUT BREAKDOWN', 'PERFORMANCE ARC', 'THEMATIC / SYMBOLIC / STRUCTURAL LOGIC', 'ANIMATION LOCKS', 'AUDIO LOCKS',
    'CONTINUITY LOCKS', 'GENERATION PRIORITY ORDER', 'FINAL STATE'];
  const RH = 66;

  // ---------------------------------------------------------------- 3. ANIMATION LOCKS (K04, word for word)
  const LOCKS = 'On model in every drawing: exactly three buttons, white with red rims; zigzags only at his wrists and ankles; no fingers, no toes. Timing on twos with holds; ones only for the bolt and the impacts. Mouths stay closed. No morphing between drawings, no motion blur. Props keep their shapes and colours.';
  const LOCK_SPANS = [[5, 11, 'exactly'], [19, 20, 'fingers'], [21, 22, 'toes'], [36, 38, 'mouths']];
  // C01's front view (tools/media/c04_05.sh: 476 x 840 from the sheet): where each lock shows on him, in crop px
  const GB = { x: 1330, y: 130, h: 800 }; GB.s = GB.h / 840; GB.w = 476 * GB.s;
  const RINGS = { exactly: [[256, 483, 62, 128]], fingers: [[85, 455, 54, 54], [420, 450, 54, 54]], toes: [[155, 745, 72, 46], [345, 745, 72, 46]], mouths: [[257, 287, 60, 34]] };

  // ---------------------------------------------------------------- 4. the nine and the line on how to use them
  const REF = 'Reference use — the images are model sheets and painted plates. Take from them the designs, colours, sizes and places, and never their layout: no grey sheet backgrounds, no rows of views side by side, no guide lines.';
  const NW = 300, NH = 170;
  const nineXY = i => i < 5 ? [130 + i * (NW + 40), 92] : [130 + (NW + 40) / 2 + (i - 5) * (NW + 40), 362];

  // ---------------------------------------------------------------- 5. the cut times (K04's [TIME] lines)
  const CUTS = [5, 5, 3, 6, 5, 4, 6, 5, 6];   // 0-5, 5-10, 10-13, 13-19, 19-24, 24-28, 28-34, 34-39, 39-45
  const BX0 = 160, BX1 = 1760, BY = 420, BH = 120, sx = s => BX0 + (BX1 - BX0) * s / 45;

  // ---------------------------------------------------------------- 6. CONTINUITY LOCKS [NEGATIVE] (K04, its fifteen items)
  const NEG = ['3D, CG, photoreal or live-action rendering', 'lens effects, a camera move', 'anyone speaking, words, music', 'lettering, letters or numbers anywhere',
    'a model-sheet layout, side-by-side views, a grey sheet background, guide lines', 'a fourth button, solid red buttons, icing on his back, fingers, toes',
    'a scowling or menacing officer, a weapon, a vehicle', 'the child in navy, in a cap or drawn as a small officer', 'faces on the biscuits', 'gifts on the cart',
    "a lantern on the side street's lamp post", 'a pink or magenta wash', 'tears', 'a look out at the viewer', 'a character drawn twice in one layout'];
  const NEG_LIT = { 6: 'scowl', 11: 'pink' };   // item index -> its word

  FILM.seq({
    id: 'C05', title: 'The prompt', chapter: 'The prompt', from: T.open,
    sound(Snd) {
      Snd.cue('page_flip', T.prompt + 0.05, { x: 560 });
      Snd.cue('card_slide', T.fifteen + 0.02, { x: 700 });
      Snd.cue('chalk_stroke', T.exactly + 0.1, { x: 1560 }); Snd.cue('chalk_stroke', T.mouths + 0.1, { x: 1560 });
      Snd.cue('card_land_2', T.nine + 0.1, { x: 960 });
      Snd.cue('tick_count', T.cutTimes + 0.15, { x: 960 }); Snd.cue('ding', T.exact + 0.05, { x: 960 });
      Snd.cue('pop', T.scowl + 0.05, { x: 1580 }); Snd.cue('pop_2', T.pink + 0.05, { x: 1580 });
    },
    shots: [
      { at: T.open, name: 'the studio: BEAT 1 and BEAT 2 over the laptop, the two prompts K04 and K05 come up on it, K04 ringed as a shot sheet; you watch', in: 'wipe', push: { from: 1.0, to: 1.03, x: 760, y: 560 },
        draw(c) {
          const t = c.t, g = c.g;
          const A = MK.studio(c, { desk: true, chair: true, laptop: { screen: (q, r) => {
            const pw = 250, ph = 318, gap = (r.w - 2 * pw) / 3;
            promptPage(q, r.x + gap, r.y + 30, pw, ph, 'K04', seg(t, T.prompt, T.prompt + 0.4), t);
            promptPage(q, r.x + 2 * gap + pw, r.y + 30, pw, ph, 'K05', seg(t, T.prompt + 0.2, T.prompt + 0.6), t);
          } } });
          const L = A.laptop, pw = 250, gap = (L.w - 2 * pw) / 3, px1 = L.x + gap + pw / 2, px2 = L.x + 2 * gap + pw * 1.5;
          [[px1, 'BEAT 1', 0], [px2, 'BEAT 2', 0.15]].forEach(([x, s, d]) => { const k = seg(t, T.beat + d, T.beat + d + 0.3, 'outCubic');
            fadeIn(g, k * 2, () => MK.chip(g, s, x, 270 - (1 - k) * 20, { px: 48, color: TEAL })); });
          MKC.ring(g, px1, L.y + 30 + 159, 160, 200, seg(t, T.director, T.director + 0.5), { color: '#FFD04A', lw: 9 });
          const look = t < T.beat ? [-1, -0.1] : t < T.prompt ? [-1, -0.45] : [-1, -0.25];
          MKC.hero(c, { x: A.hero.x, y: A.hero.y, s: A.hero.s, face: -1, mood: t < T.director ? 'keen' : 'smile', look, turn: 0.35, nod: FILM.nod(t, [T.director + 0.3]) * 0.4, blinks: [T.open + 1.4, T.director + 1.0] });
          STAGE.chapterCard(c, T.open + 0.05, T.open + 1.9, 'The prompt', { x: 1330, y: 230 });
        } },
      { at: T.fifteen, name: 'K04\'s fifteen sections in order, a highlight running down them to FINAL STATE; 15 SECTIONS', in: 'cut', push: { from: 1.0, to: 1.02, x: 700, y: 540 },
        draw(c) {
          const t = c.t, g = c.g;
          MKB.bg(c, '#D3E5E2');
          const k = seg(t, T.fifteen, T.fifteen + 0.4, 'outCubic'), PX = 80 - (1 - k) * 600, PY = 66, PW = 1270, PH = 948;
          g.save(); g.globalAlpha *= Math.min(1, k * 2);
          paper(g, PX, PY, PW, PH, { band: 'AUTEUR VIDEO PROMPT · K04' });
          const top = PY + 110 + 26, scroll = 190 * seg(t, T.fifteen + 1.3, T.order + 0.6, 'inOutCubic');
          g.save(); g.beginPath(); g.rect(PX + 4, PY + 114, PW - 8, PH - 118); g.clip();
          // the highlight runs down the sections in order and rests on the last, FINAL STATE
          const sweep = seg(t, T.fifteen + 0.2, T.order + 0.8), si = sweep * (SECTIONS.length - 1), swA = 1;
          if (sweep > 0 && swA > 0) { g.save(); g.globalAlpha *= swA; MKB.rr(g, PX + 22, top + si * RH - scroll + 2, PW - 44, RH - 4, 12); g.fillStyle = '#FFF0C2'; g.fill(); g.restore(); }
          SECTIONS.forEach((s, i) => { const y = top + i * RH + RH / 2 - scroll;
            txt(g, String(i + 1), PX + 70, y + 2, { px: 48, color: '#8A8F99', align: 'right', weight: 800 });
            txt(g, s, PX + 100, y + 2, { px: 48, color: '#2D3340', align: 'left', weight: 800 }); });
          g.restore(); g.restore();
          // the count, as it is said
          fadeIn(g, seg(t, T.fifteen, T.fifteen + 0.25), () => MK.bigText(g, '15', 1610, 380, { px: 230, color: '#FFD04A' }));
          fadeIn(g, seg(t, T.sections, T.sections + 0.25), () => MK.chip(g, 'SECTIONS', 1610, 470, { px: 48, color: '#2B2F36' }));
        } },
      { at: T.locks, name: 'ANIMATION LOCKS in the prompt\'s own words, lit as said (three buttons, no fingers, no toes, mouths closed); the same rings on Gingerbread\'s sheet', in: 'cut', push: { from: 1.0, to: 1.025, x: 960, y: 540 },
        draw(c) {
          const t = c.t, g = c.g;
          MKB.bg(c, '#D3E5E2');
          const pk = seg(t, T.locksW, T.locksW + 0.4, 'outCubic'), PX = 80 - (1 - pk) * 500, PY = 190, PW = 1160, PH = 640;
          g.save(); g.globalAlpha *= Math.min(1, pk * 2);
          paper(g, PX, PY, PW, PH, { band: 'ANIMATION LOCKS' });
          const lockK = seg(t, T.locksW, T.locksW + 0.4);
          if (lockK > 0) MKB.padlock(g, PX + PW - 70, PY + 62, 0.42, seg(lockK, 0.3, 1, 'outBack'), Math.min(1, lockK * 3));
          const ws = words(LOCKS, T.locksW + 0.2, 1.0), at = { exactly: T.exactly, fingers: T.fingers, toes: T.toes, mouths: T.mouths };
          LOCK_SPANS.forEach(([i0, i1, key]) => litSpan(ws, i0, i1, seg(t, at[key], at[key] + 0.45), LIT, '#6E3208'));
          ws.forEach(w => { w.a = seg(t, w.at, w.at + 0.2); });
          prose(g, ws, PX + 44, PY + 140, PW - 88, { px: 48 });
          g.restore();
          // Gingerbread's sheet, ringed where the locks bite
          MKB.photo(g, 'b_c01_front', GB.x, GB.y, GB.w, GB.h, { rot: 1.2 });
          for (const key of ['exactly', 'fingers', 'toes', 'mouths']) RINGS[key].forEach(([x, y, rx, ry]) =>
            MKC.ring(g, GB.x + x * GB.s, GB.y + y * GB.s, rx * GB.s, ry * GB.s, seg(t, at[key], at[key] + 0.45), { color: '#FFD04A', lw: 8 }));
        } },
      { at: T.nine, name: 'the nine sheets K04 attaches, in order, each as its @Image number; the Reference use line: take the designs lit, never their layout lit red', in: 'cut', push: { from: 1.0, to: 1.02, x: 960, y: 540 },
        draw(c) {
          const t = c.t, g = c.g;
          MKB.bg(c, '#D3E5E2');
          NINE.forEach((id, i) => { const [x, y] = nineXY(i), at = T.nine + 0.08 * i, k = seg(t, at, at + 0.35, 'outCubic');
            MKB.photo(g, 'omc_s_' + id, x, y + (1 - k) * 50, NW, NH, { a: Math.min(1, k * 2), rot: [-0.8, 0.6, -0.5, 0.9, -0.4][i % 5] }); });
          NINE.forEach((id, i) => { const [x, y] = nineXY(i), at = T.images + 0.07 * i, k = seg(t, at, at + 0.25, 'outCubic');
            fadeIn(g, k * 2, () => MK.chip(g, '@Image ' + (i + 1), x + NW / 2, y + NH + 22 + (1 - k) * 16, { px: 48, color: PLUM })); });
          const rk = seg(t, T.oneLine, T.oneLine + 0.45, 'outCubic');
          if (rk > 0) {
            g.save(); g.globalAlpha *= Math.min(1, rk * 2); const PY = 640 + (1 - rk) * 80;
            paper(g, 120, PY, 1680, 330);
            const ws = REF.split(' ').map(t => ({ t }));
            for (let i = 0; i <= 1; i++) { ws[i].weight = 900; ws[i].color = PLUM; }
            litSpan(ws, 11, 19, seg(t, T.take, T.take + 0.9), LIT_GO, '#1F5A2A');
            litSpan(ws, 20, ws.length - 1, seg(t, T.never, T.never + 1.0), LIT_NO, '#8A2018');
            prose(g, ws, 166, PY + 36, 1600, { px: 48 });
            g.restore();
          }
        } },
      { at: T.cutTimes, name: 'the nine cut times on a 45 s bar (5 5 3 6 5 4 6 5 6), braced and summed: 45 s, the take\'s length; the mode line; you nod', in: 'cut', push: { from: 1.0, to: 1.02, x: 960, y: 540 },
        draw(c) {
          const t = c.t, g = c.g;
          MKB.bg(c, '#D3E5E2');
          fadeIn(g, seg(t, T.cutW, T.cutW + 0.3), () => MK.chip(g, 'CUT-BY-CUT BREAKDOWN', 960, 136 + (1 - seg(t, T.cutW, T.cutW + 0.3, 'outCubic')) * 20, { px: 56, color: '#2B2F36' }));
          let s0 = 0;
          CUTS.forEach((d, i) => { const at = T.cutTimes + 0.1 + 0.11 * i, k = seg(t, at, at + 0.22, 'outCubic'); const x0 = sx(s0), x1 = sx(s0 + d);
            if (k > 0) { g.save(); g.globalAlpha *= Math.min(1, k * 2); const w = (x1 - x0) * k;
              MKB.rr(g, x0 + 3, BY, Math.max(1, w - 6), BH, 14); MKB.ink(g, i % 2 ? '#3A8594' : '#2E6E7B', 4);
              txt(g, String(d), x0 + (x1 - x0) / 2, BY + BH / 2 + 3, { px: 56, color: '#FFFFFF' });
              txt(g, String(s0 + d), x1, BY + BH + 50, { px: 48, color: '#4A4F59', weight: 800 });
              if (i === 0) txt(g, '0', x0, BY + BH + 50, { px: 48, color: '#4A4F59', weight: 800 });
              g.restore(); }
            s0 += d; });
          // the brace over the whole bar, then the sum
          const bk = seg(t, T.addUp, T.addUp + 0.5, 'inOutCubic');
          if (bk > 0) { const xm = (BX0 + BX1) / 2, hw = (BX1 - BX0) / 2 * bk, y = BY - 30; g.save(); g.lineCap = 'round'; g.lineJoin = 'round';
            for (const [lw, col] of [[14, INK], [8, ORANGE]]) { g.lineWidth = lw; g.strokeStyle = col; g.beginPath(); g.moveTo(xm - hw, y + 24); g.quadraticCurveTo(xm - hw, y, xm - hw + 30, y); g.lineTo(xm - 30, y); g.lineTo(xm, y - 26); g.lineTo(xm + 30, y); g.lineTo(xm + hw - 30, y); g.quadraticCurveTo(xm + hw, y, xm + hw, y + 24); g.stroke(); }
            g.restore(); }
          const p = FILM.pop(t, T.exact, 0.4);
          if (p.on) { g.save(); g.globalAlpha *= p.a; g.translate(960, 314); g.scale(p.s, p.s); MK.bigText(g, '45 s', 0, 0, { px: 120, color: '#FFD04A' }); g.restore(); }
          // the mode line, as the prompt writes it, for the take
          const mk = seg(t, T.takeW, T.takeW + 0.4, 'outCubic');
          if (mk > 0) { g.save(); g.globalAlpha *= Math.min(1, mk * 2); const y = 700 + (1 - mk) * 40;
            paper(g, 240, y, 1180, 120, { fill: '#FFF6E2' }); txt(g, 'Reference mode · 45 s · 9 cuts · 16:9', 830, y + 62, { px: 48, font: MONO, weight: 700, color: PLUM }); g.restore(); }
          MKC.hero(c, { x: 1700, y: 1012, s: 0.42, face: -1, mood: t < T.exact ? 'keen' : 'smile', look: [-0.8, -0.9], turn: 0.3, nod: FILM.nod(t, [T.exact + 0.2]) * 0.5, blinks: [T.cutTimes + 1.0] });
        } },
      { at: T.fault, name: 'CONTINUITY LOCKS [NEGATIVE]: the fifteen faults by name; the scowl lit (the officers\' sheet that scowled), the pink wash lit (the trailer frame)', in: 'cut', push: { from: 1.0, to: 1.02, x: 700, y: 540 },
        draw(c) {
          const t = c.t, g = c.g;
          MKB.bg(c, '#D3E5E2');
          const k = seg(t, T.fault, T.fault + 0.4, 'outCubic'), PX = 80 - (1 - k) * 600, PY = 66, PW = 1170, PH = 948;
          g.save(); g.globalAlpha *= Math.min(1, k * 2);
          paper(g, PX, PY, PW, PH, { band: 'CONTINUITY LOCKS' });
          const top = PY + 110 + 24, lh = 62, pad = 44, maxW = PW - 2 * pad - 40;
          const lit = i => { const key = NEG_LIT[i]; return key ? seg(t, T[key], T[key] + 0.35) : 0; };
          // the list: [NEGATIVE], then one fault a row, wrapped; it scrolls to keep the lit ones in view
          const rows = NEG.map(s => MKB.wrap(g, s, maxW, 48, 800));
          const ys = []; let y = top + lh + 16; rows.forEach(r => { ys.push(y); y += r.length * lh + 10; });
          const scroll = lerp(0, Math.max(0, ys[11] + rows[11].length * lh - (PY + PH - 30)), seg(t, T.scowl + 0.3, T.pink - 0.1, 'inOutCubic'));
          g.save(); g.beginPath(); g.rect(PX + 4, PY + 114, PW - 8, PH - 118); g.clip(); g.translate(0, -scroll);
          const nk = seg(t, T.negatives, T.negatives + 0.35);
          if (nk > 0) { g.save(); g.font = '700 48px ' + MONO; const nw = g.measureText('[NEGATIVE]').width; g.globalAlpha *= Math.min(1, nk * 3); MKB.rr(g, PX + pad - 10, top + 4, (nw + 20) * nk, lh - 8, 10); g.fillStyle = LIT_NO; g.fill(); g.restore(); }
          fadeIn(g, nk * 3, () => txt(g, '[NEGATIVE]', PX + pad, top + lh / 2, { px: 48, font: MONO, weight: 700, color: RED, align: 'left' }));
          rows.forEach((r, i) => { const at = T.fault + 0.3 + 0.12 * i, a = seg(t, at, at + 0.25); if (a <= 0) return; const lk = lit(i);
            g.save(); g.globalAlpha *= a;
            if (lk > 0) { g.save(); g.globalAlpha *= Math.min(1, lk * 3); MKB.rr(g, PX + 22, ys[i] - 6, (PW - 44) * clamp(lk * 1.6, 0, 1), r.length * lh + 2, 12); g.fillStyle = LIT_NO; g.fill(); g.lineWidth = 3.4; g.strokeStyle = RED; g.stroke(); g.restore(); }
            txt(g, '·', PX + pad + 8, ys[i] + lh / 2, { px: 48, color: '#8A8F99' });
            r.forEach((ln, j) => txt(g, ln, PX + pad + 40, ys[i] + lh / 2 + j * lh, { px: 48, align: 'left', weight: lk > 0 ? 900 : 800, color: lk > 0 ? '#8A2018' : '#2D3340' }));
            g.restore(); });
          g.restore(); g.restore();
          // the faults already seen: the officers' sheet that scowled, the trailer frame with the pink wash
          const s1 = FILM.pop(t, T.scowl, 0.4); if (s1.on) { g.save(); g.globalAlpha *= s1.a; g.translate(1585, 330); g.scale(s1.s, s1.s); MKB.photo(g, 'b_c02_scowl', -210, -210, 420, 420, { rot: -2 }); g.restore(); }
          const s2 = FILM.pop(t, T.pink, 0.4); if (s2.on) { g.save(); g.globalAlpha *= s2.a; g.translate(1575, 760); g.scale(s2.s, s2.s); MKB.photo(g, 'b_trailer_pink', -235, -132, 470, 264, { rot: 2 }); g.restore(); }
        } },
    ],
  });
})();
