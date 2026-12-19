/* C07 · REFERENCES ("Osita's order" to "the one thing the shot needs")
   The corkboard fills with the 64 locked references, places first; the location contact boards flip, rounds 2 to 5, the kept
   winners pinned beside them; an empty audition mark under a spotlight, then Serath's casting still; the author's YES on their
   chair, and her sheet rises from it with the others behind; two bell candidates, the author's note on the chair, one fades;
   the Q01 board, eight images numbered in order; the flat green valley reference and the flat green take it gave; the free
   relight wiped across the whole picture; a library shelf of blank
   stills, padlocked, the repository folder empty; the bell's labelled sheet cropped to its one view as the labels fall. */
(function () {
  'use strict';
  const F = '../../ai-film/the-weight-of-heaven/';
  const REFS = {
    LOCATIONS: ['ENV_E01_cathedral', 'ENV_E02_council-chamber', 'ENV_E03_anvil-vale', 'ENV_E04_beneath-orison', 'ENV_E05_basalt-plain', 'ENV_E06_the-weir', 'ENV_E07_sarn-vale',
      'ENV_E08_treaty-house-courtyard', 'ENV_E09_treaty-house-hall', 'ENV_E10_flagship-bridge', 'ENV_E11_gun-deck', 'ENV_E12_orison-whole', 'ENV_E13_lowest-terrace'],
    PROPS: ['PROP_P01_marriage-bell', 'PROP_P02_gold-collar', 'PROP_P03_seal-ring', 'PROP_P04_lifting-warrant', 'PROP_P05_the-shard', 'PROP_P06_wooden-bowl', 'PROP_P07_gold-cup',
      'PROP_P08_the-truce', 'PROP_P09_karsts-lamp', 'PROP_P10_signal-post', 'PROP_P11_anchor-and-chain', 'PROP_P12_weir-wheel', 'PROP_P13_petal-basket', 'PROP_P14_warrant-stones',
      'PROP_P15_spears', 'PROP_P16_ox-and-yoke', 'PROP_P17_banners', 'PROP_P18_gun-and-lanyard', 'PROP_P19_farmers-flask', 'PROP_P21_bell-hammer'],
    SHIPS: ['SHIP_V01_flagship', 'SHIP_V02_ship-of-the-line', 'SHIP_V03_small-ship', 'SHIP_V04_cutter', 'SHIP_V05_bell-barge', 'SHIP_V06_six-kingdoms'],
    CHARACTERS: ['CHAR_C01_serath', 'CHAR_C02_karst', 'CHAR_C03_marl', 'CHAR_C04_cassiel', 'CHAR_C05_hierophant', 'CHAR_C06_chancellor', 'CHAR_C07_flag-captain', 'CHAR_C08_engineer',
      'CHAR_C09_farmer', 'CHAR_C10_petal-girl', 'CHAR_C11_gunner', 'CHAR_C12_farmers-daughter'],
    SUPPORTING: ['CHAR_S01_bride', 'CHAR_S02_groom', 'CHAR_S03_aide', 'CHAR_S04_lieutenant', 'CHAR_S05_boy-on-shoulders', 'CHAR_S06_jumping-boy', 'CHAR_S07_woman-with-door'],
    CROWDS: ['CROWD_K01_wedding-guests', 'CROWD_K02_admirals', 'CROWD_K03_refugees', 'CROWD_K04_armies', 'CROWD_K05_fleet-crew', 'CROWD_K06_terrace-people'],
  };
  const media = {};
  for (const g in REFS) for (const n of REFS[g]) media['b_r_' + n] = 'out/media/b/refs/' + n + '.jpg';
  Object.assign(media, {
    b_loc2: 'out/media/b/loc_round2.jpg', b_loc3: 'out/media/b/loc_round3.jpg', b_loc4: 'out/media/b/loc_round4.jpg', b_loc5: 'out/media/b/loc_round5.jpg',
    b_casting: 'out/media/b/casting_serath.jpg', b_sheet1: 'out/media/b/sheet_C01_serath.jpg', b_sheet2: 'out/media/b/sheet_C02_karst.jpg', b_sheet3: 'out/media/b/sheet_C03_marl.jpg',
    b_sheet4: 'out/media/b/sheet_C04_cassiel.jpg', b_sheet5: 'out/media/b/sheet_C05_hierophant.jpg',
    b_bell_a: 'out/media/b/cand_bell_a.jpg', b_bell_b: 'out/media/b/cand_bell_b.jpg', b_q01refs: F + 'design/boards/Q01_refs.jpg',
    b_vale_flat: 'out/media/b/vale_flat.jpg', b_vale_relit2: 'out/media/b/vale_relit.jpg', b_q03a: 'out/media/b/q03a_t1.jpg',
    b_bell_sheet: 'out/media/b/bell_sheet.jpg', b_bell_crop: 'out/media/b/bell_crop.jpg',
  });
  MK.add(media);
  const { W, Wend } = FILM.from(FILM.W('ositas order'));
  const { seg, clamp, lerp } = FILM;
  const T = {
    open: W('ositas order'), refs: W('references before video'), places: W('places before people'), people: W('people'),
    rounds: W('locations took five rounds'), later: W('later rounds kept'), agrees: W('every place agrees'),
    actors: W('there are no actors'), cast: W('so each character'), still: W('in one still'), approved: W('once osita approved'), sheet: W('it became a sheet'),
    one: W('one candidate per'), rule: W('rule after claude'), pairs: W('a batch in pairs'), eight: W('a take gets at most'), order: W('in a stated order'),
    light: W('and the model takes'), flat: W('a flat green reference'), shot: W('flat green shot'), relit: W('so claude relit'), free: W('for free'),
    study: W('for study'), library: W('a library of film stills'), terms: W('its terms forbid'), none: W('none of its frames'), repo: W('the repository'),
    copy: W('copy this'), back: W('comes back'), crop: W('crop each reference'), needs: W('the shot needs'),
  };
  T.next = FILM.W('every take is driven');
  T.castW = W('cast', { after: T.cast }); T.approvedW = W('approved', { after: T.approved }); T.sheetW = W('sheet', { after: T.sheet }); T.ruleW = W('rule', { after: T.rule });
  const BG = '#BFD9D6', BG2 = '#D3E5E2', DARK = '#23272E';
  // the board's groups (two rows): name, ids, columns, x, y of its first thumbnail; thumbnails 132 x 74 on a 142 x 84 pitch
  const TW = 132, TH = 74, PX = 142, PY = 80;
  const GROUPS = [['LOCATIONS', 'LOCATIONS', 5, 150, 300], ['PROPS', 'PROPS', 6, 900, 300], ['SHIPS', 'SHIPS', 2, 150, 735], ['CHARACTERS', 'CHARACTERS', 4, 450, 735],
    ['SUPPORTING', 'SUPPORTING', 3, 1050, 735], ['CROWDS', 'CROWDS', 2, 1510, 735]];
  // the bell sheet's own printed labels (fractions of the sheet), covered by chips that fall away
  const LABELS = [['FRONT', 0.621, 0.476], ['SIDE VIEW', 0.868, 0.476], ['SIDE VIEW', 0.621, 0.965], ['BACK VIEW', 0.868, 0.965], ['HERO 3/4 VIEW', 0.227, 0.962]];
  const ORDER = { LOCATIONS: 0, PROPS: 1, SHIPS: 1, CHARACTERS: 2, SUPPORTING: 2, CROWDS: 2 };

  FILM.seq({
    id: 'C07', title: 'References', chapter: 'References', from: T.open,
    sound(S) {
      S.cue('card_land_1', T.refs + 0.1, { x: 500 }); S.cue('card_land_2', T.places + 0.2, { x: 1100 }); S.cue('card_land_3', T.people, { x: 1500 });
      S.cue('page_flip', T.rounds + 0.1, { x: 960 }); S.cue('page_flip', T.rounds + 1.6, { x: 960 }); S.cue('page_flip', T.later + 1.1, { x: 960 }); S.cue('page_flip', T.later + 2.6, { x: 960 });
      S.cue('spotlight', T.actors, { x: 900 }); S.cue('camera_shutter', T.still, { x: 900 }); S.cue('stamp_yes', T.approvedW, { x: 300 }); S.cue('card_land_1', T.sheetW + 0.2, { x: 860 });
      S.cue('fade_shimmer', T.ruleW, { x: 1300 }); S.cue('click', T.eight + 0.3, { x: 960 });
      S.cue('whoosh', T.relit + 0.4, { x: 960 }); S.cue('lock', T.none - 0.1, { x: 960 }); S.cue('chalk_stroke', T.crop, { x: 960 });
    },
    shots: [
      { at: T.open, name: 'the corkboard fills with the 64 locked references, grouped: places first, then props and ships, then people', in: { type: 'wipe', dir: 'right' }, push: { from: 1.0, to: 1.02, x: 960, y: 600 },
        draw(c) {
          MKB.bg(c, BG); const g = c.g, t = c.t;
          MK.cork(g, 116, 196, 1688, 794, {});
          GROUPS.forEach(([key, label, cols, gx, gy]) => {
            const ids = REFS[key], t0 = [T.open + 0.8, T.places - 0.3, T.people - 0.2][ORDER[key]];
            const hk = seg(t, t0 - 0.2, t0 + 0.2); if (hk > 0) { g.save(); g.globalAlpha *= hk; MK.chip(g, ids.length + ' ' + label, gx - 6, gy - 50, { px: 48, align: 'left', color: key === 'LOCATIONS' ? '#EC9547' : '#3A8594' }); g.restore(); }
            ids.forEach((n, i) => {
              const k = seg(t, t0 + i * 0.05, t0 + 0.3 + i * 0.05, 'outCubic'); if (k <= 0) return;
              const x = gx + (i % cols) * PX, y = gy + Math.floor(i / cols) * PY - (1 - k) * 40;
              MKB.photo(g, 'b_r_' + n, x, y, TW, TH, { border: 4, a: clamp(k * 2, 0, 1), rot: ((i * 37) % 7 - 3) * 0.5, shadow: false });
            });
          });
          STAGE.chapterCard(c, T.open + 0.05, T.open + 1.9, 'References');
        } },
      { at: T.rounds, name: 'the location boards flip, round 2 to round 5; the kept winners go up beside them, attached to the next round', in: { type: 'slide', dir: 'left' },
        draw(c) {
          MKB.bg(c, BG2); const g = c.g, t = c.t;
          const R = [['b_loc2', 'ROUND 2', T.rounds], ['b_loc3', 'ROUND 3', T.rounds + 1.5], ['b_loc4', 'ROUND 4', T.later + 1.0], ['b_loc5', 'ROUND 5', T.later + 2.5]];
          let cur = 0; R.forEach((r, i) => { if (t >= r[2]) cur = i; });
          const [img, lab, t0] = R[cur], k = seg(t, t0, t0 + 0.35, 'outCubic');
          if (cur > 0) { const p = R[cur - 1]; MKB.contain(g, p[0], 470, 110, 1050, 780, { rot: -2 + cur, border: 8, a: 1 - k }); }
          const r = MKB.contain(g, img, 470 + (1 - k) * 400, 110, 1050, 780, { rot: 1 - cur * 0.6, border: 8, a: clamp(k * 2, 0, 1) });
          MK.chip(g, lab, 995, 960, { px: 50, color: '#EC9547' });
          // the kept winners, pinned on the left as each round passes (they ride into the next round as references)
          const kept = ['b_r_ENV_E01_cathedral', 'b_r_ENV_E03_anvil-vale', 'b_r_ENV_E05_basalt-plain', 'b_r_ENV_E06_the-weir', 'b_r_ENV_E07_sarn-vale', 'b_r_ENV_E12_orison-whole', 'b_r_ENV_E09_treaty-house-hall'];
          const kk = seg(t, T.later, T.agrees + 1.0); const nk = Math.floor(kk * kept.length + 1e-6);
          MKB.text(g, 'KEPT', 230, 110, { px: 48, weight: 900, color: '#28606C' });
          for (let i = 0; i < nk; i++) MKB.photo(g, kept[i], 110, 160 + i * 118, 240, 103, { border: 5, rot: (i % 2 ? 1 : -1) * 1.5 });
          if (kk > 0) { g.save(); g.globalAlpha *= clamp(kk * 4, 0, 1); g.setLineDash([12, 10]); g.lineWidth = 5; g.strokeStyle = '#28606C'; g.beginPath(); g.moveTo(370, 500); g.lineTo(450, 500); g.stroke(); g.setLineDash([]); g.restore(); }
        } },
      { at: T.actors, name: 'no actors: an empty mark under a spotlight; you wonder; on "cast" the casting still', in: 'cut', push: { from: 1.0, to: 1.05, x: 900, y: 560 },
        draw(c) {
          MKB.bg(c, '#2E3440'); const g = c.g, t = c.t;
          g.save(); const sp = seg(t, T.actors, T.actors + 0.4); g.globalAlpha *= sp; g.beginPath(); g.moveTo(820, 0); g.lineTo(1000, 0); g.lineTo(1300, 960); g.lineTo(520, 960); g.closePath(); g.fillStyle = 'rgba(255,240,200,0.18)'; g.fill();
          g.beginPath(); g.ellipse(910, 960, 390, 70, 0, 0, 7); g.fillStyle = 'rgba(255,240,200,0.32)'; g.fill(); g.restore();
          g.lineWidth = 12; g.strokeStyle = '#EC9547'; g.lineCap = 'round'; g.beginPath(); g.moveTo(870, 920); g.lineTo(950, 1000); g.moveTo(950, 920); g.lineTo(870, 1000); g.stroke();
          const k = seg(t, T.castW, T.castW + 0.6, 'outCubic');
          if (k > 0) MKB.photo(g, 'b_casting', 520, 180 + (1 - k) * 80, 780, 435, { a: k, border: 12, rot: -1 });
          if (k > 0.5) MK.chip(g, 'CASTING STILL', 910, 700, { px: 48, color: '#3A8594' });
          MKB.hero(c, { x: 1580, y: 1010, s: 0.62, face: -1, pose: k > 0.5 ? 'hands_clasped' : 'think', expr: k > 0.5 ? 'hopeful' : 'confused', look: [1, k > 0.5 ? -0.3 : 0.4], turn: 0.4 });
        } },
      { at: T.approved, name: 'the author approves the face: YES stamped on their chair; her three-panel sheet rises from the chair, the other sheets behind it', in: 'cut', push: { from: 1.0, to: 1.04, x: 960, y: 520 },
        draw(c) {
          MKB.bg(c, BG); const g = c.g, t = c.t;
          const k = seg(t, T.sheetW - 0.3, T.sheetW + 0.3, 'outCubic');
          // the author's chair, bottom left, in a pool of light: the approval lands on it
          const pool = g.createRadialGradient(220, 1004, 10, 220, 1004, 260); pool.addColorStop(0, 'rgba(255,255,255,0.5)'); pool.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = pool; g.beginPath(); g.ellipse(220, 1006, 260, 64, 0, 0, 7); g.fill();
          const CH = MK.chair(g, 220, 1012, 0.62, { stamp: { text: 'YES', k: seg(t, T.approvedW, T.approvedW + 0.3), color: '#3E9A57' } });
          ['b_sheet5', 'b_sheet4', 'b_sheet3', 'b_sheet2'].forEach((n, i) => { const kk = seg(t, T.sheetW + 0.3 + i * 0.15, T.sheetW + 0.7 + i * 0.15, 'outCubic'); if (kk > 0) MKB.photo(g, n, 1000 + (3 - i) * 44, 110 + (3 - i) * 36 + (1 - kk) * 60, 595, 332, { a: kk, rot: 3 + i, border: 8 }); });
          const ok = seg(t, T.approvedW, T.approvedW + 0.3);   // the face, approved: its frame turns green as the chair is stamped
          MKB.photo(g, 'b_casting', lerp(560, 420, k), lerp(170, 110, k), lerp(800, 520, k), lerp(447, 291, k), { border: 12, rot: -1, frame: ok > 0.5 ? '#9ED9A8' : undefined });
          // her sheet rises out of the chair to its place
          if (k > 0) { const bx = CH.back[0], by = CH.back[1]; MKB.photo(g, 'b_sheet1', lerp(bx - 90, 420, k), lerp(by - 50, 420, k), lerp(180, 860, k), lerp(100, 480, k), { a: clamp(k * 3, 0, 1), rot: 1.5 * k, border: lerp(4, 12, k) }); }
          if (k > 0.6) MK.chip(g, 'C01 · SERATH', 850, 960, { px: 48, color: '#3A8594' });
        } },
      { at: T.one, name: 'one candidate per image: two bell candidates; on "rule" the author\'s note drops on their chair, one candidate fades and the other grows to the middle; the batch in pairs', in: { type: 'slide', dir: 'left' }, push: { from: 1.0, to: 1.03, x: 960, y: 480 },
        draw(c) {
          MKB.bg(c, BG2); const g = c.g, t = c.t;
          const f = seg(t, T.ruleW, T.ruleW + 0.6), m = seg(t, T.ruleW + 0.3, T.ruleW + 1.1, 'inOutCubic');
          // the rule is the author's: a note on their chair (bottom left)
          MK.chair(g, 200, 1012, 0.5, { note: seg(t, T.ruleW, T.ruleW + 0.5) });
          const aw = lerp(820, 1000, m), ah = aw * 614 / 1100;
          MKB.photo(g, 'b_bell_b', 990, 220, 820, 458, { rot: 1.5, border: 10, a: 1 - f, grey: f });   // the pair in the middle of the frame
          MKB.photo(g, 'b_bell_a', lerp(110, 1060 - aw / 2, m), lerp(220, 150, m), aw, ah, { rot: lerp(-1.5, 0, m), border: 10 });
          MK.chip(g, 'A', lerp(150, 1060 - aw / 2 + 40, m), lerp(260, 190, m), { px: 48, color: '#3A8594' }); if (f < 1) { g.save(); g.globalAlpha *= 1 - f; MK.chip(g, 'B', 1030, 260, { px: 48, color: '#3A8594' }); g.restore(); }
          const p = MKB.slide(t, W('pairs', { after: T.pairs }), 0.4, 60); if (p.on) { g.save(); g.globalAlpha *= p.a; MKB.text(g, 'the first batch: 2 each, $3.60', 1060, 860 + p.d, { px: 52, weight: 800, color: '#4A4F59' }); g.restore(); }
        } },
      { at: T.eight, name: 'the Q01 board: eight images, numbered in their stated order', in: { type: 'slide', dir: 'up' }, push: { from: 1.0, to: 1.03, x: 960, y: 520 },
        draw(c) {
          MKB.bg(c, BG); const g = c.g, t = c.t;
          const s = 1720 / 2310, x0 = 100, y0 = 250; MKB.photo(g, 'b_q01refs', x0, y0, 1720, 782 * s, { border: 12 });   // centred (the numbers carry "at most eight, in order")
          for (let i = 0; i < 8; i++) { const k = seg(t, T.eight + 0.3 + i * 0.32, T.eight + 0.55 + i * 0.32, 'outCubic'); if (k <= 0) continue;
            const px = x0 + (60 + (i % 4) * 577) * s, py = y0 + (110 + Math.floor(i / 4) * 384) * s;
            g.save(); g.globalAlpha *= k; g.beginPath(); g.arc(px, py, 40, 0, 7); MKB.ink(g, '#EC9547', 4.6); MKB.text(g, String(i + 1), px, py + 2, { px: 50, weight: 900, color: '#FFFFFF' }); g.restore(); }
        } },
      { at: T.light, name: 'the studio: the model takes its light from the picture you attach: the flat green valley reference on the laptop', in: 'cut', push: { from: 1.0, to: 1.03, x: 900, y: 540 },
        draw(c) {
          const g = c.g, t = c.t;   // the studio: the reference you attach, open on the laptop
          const A = MK.studio(c, { shelf: true, book: true, desk: true, chair: true, laptop: { cx: 560, screen: (q, r) => { const im = MK.img.b_vale_flat; if (!im) return; const h = r.w * im.height / im.width; q.drawImage(im, r.x, r.y + (r.h - h) / 2, r.w, h); } } });
          MK.chip(g, 'THE REFERENCE · ANVIL VALE', 1110, 150, { px: 48, color: '#3A8594' });
          MKB.hero(c, { x: A.hero.x, y: A.hero.y, s: A.hero.s, face: -1, pose: t > W('attach', { after: T.light }) ? 'hands_clasped' : 'think', expr: t > T.light + 1.5 ? 'hopeful' : 'neutral', look: [1, -0.15], turn: 0.4 });
        } },
      { at: T.flat, name: 'a flat green reference gave a flat green shot: the reference beside take 1 of Q03A', in: { type: 'slide', dir: 'left' }, push: { from: 1.0, to: 1.03, x: 960, y: 450 },
        draw(c) {
          MKB.bg(c, BG2); const g = c.g, t = c.t;
          MKB.photo(g, 'b_vale_flat', 100, 90, 960, 412, { rot: -1, border: 10 }); MK.chip(g, 'REFERENCE', 1420, 170, { px: 48, color: '#3A8594' });
          const sl = MKB.slide(t, W('gave', { after: T.flat }), 0.45, 80), ak = seg(t, W('gave', { after: T.flat }) - 0.1, W('gave', { after: T.flat }) + 0.4, 'outCubic');
          if (ak > 0) {   // "gave": an arrow from the reference down to the take it gave
            const P = (u) => { const a = 1 - u; return [a * a * 1090 + 2 * a * u * 1420 + u * u * 1440, a * a * 330 + 2 * a * u * 330 + u * u * 530]; };
            g.save(); g.lineCap = 'round'; g.lineJoin = 'round'; g.beginPath(); for (let i = 0; i <= 24; i++) { const [px, py] = P(ak * i / 24); i ? g.lineTo(px, py) : g.moveTo(px, py); }
            g.lineWidth = 18; g.strokeStyle = MKB.INK; g.stroke(); g.lineWidth = 10; g.strokeStyle = '#FFFFFF'; g.stroke();
            if (ak > 0.95) { g.beginPath(); g.moveTo(1404, 500); g.lineTo(1440, 548); g.lineTo(1474, 498); g.lineWidth = 18; g.strokeStyle = MKB.INK; g.stroke(); g.lineWidth = 10; g.strokeStyle = '#FFFFFF'; g.stroke(); }
            g.restore(); }
          MKB.photo(g, 'b_q03a', 860, 570 + sl.d, 960, 418, { rot: 1, border: 10, a: sl.a }); if (sl.on) { g.save(); g.globalAlpha *= sl.a; MK.chip(g, 'TAKE · Q03A', 480, 800, { px: 48, color: '#D9443B' }); g.restore(); }
        } },
      { at: T.relit, name: 'Claude relit the reference first, for free: a wipe from flat to low light', in: 'cut', push: { from: 1.0, to: 1.03, x: 960, y: 480 },
        draw(c) {
          MKB.bg(c, BG2); const g = c.g, t = c.t;
          const x = 140, y = 70, w = 1640, h = 1640 * 686 / 1600, u = seg(t, T.relit + 0.3, T.relit + 1.6, 'inOutCubic');   // the whole picture, as it was a moment ago
          MKB.photo(g, 'b_vale_flat', x, y, w, h, { border: 12 });
          g.save(); g.beginPath(); g.rect(x, y, w * u, h); g.clip(); MKB.photo(g, 'b_vale_relit2', x, y, w, h, { border: 0, shadow: false }); g.restore();
          if (u > 0 && u < 1) { g.fillStyle = '#FFFFFF'; g.fillRect(x + w * u - 5, y, 10, h); g.lineWidth = 3; g.strokeStyle = MKB.INK; g.strokeRect(x + w * u - 5, y, 10, h); }
          if (u < 0.86) { g.save(); g.globalAlpha *= 1 - seg(u, 0.7, 0.86); MK.chip(g, 'BEFORE', x + w - 150, y + 60, { px: 48, color: '#5B616C' }); g.restore(); } if (u > 0.2) { g.save(); g.globalAlpha *= seg(u, 0.2, 0.4); MK.chip(g, 'RELIT', x + 120, y + 60, { px: 48, color: '#3A8594' }); g.restore(); }
          const tg = MKB.slide(t, W('free', { after: T.relit }), 0.4, 100); if (tg.on) MKB.tag(g, 960, 900 + tg.d, 0.95, '$0', 'relit in code', { a: tg.a, rot: -2 });
        } },
      { at: T.study, name: 'for study, a library of film stills: a shelf of blank frames (none shown); Claude reads', in: 'cut', push: { from: 1.0, to: 1.04, x: 760, y: 520 },
        draw(c) {
          MKB.bg(c, '#E9DCC4'); const g = c.g, t = c.t;
          MKB.shelf(g, 110, 210, 1150, 740, { sign: 'STILLSLAB' });
          MK.term(g, 1300, 260, 560, 420, { title: 'Claude Code', px: 44, typed: (t - T.study - 0.3) * 24, lines: [{ who: 'claude', text: 'read StillsLab' }, { text: 'Villeneuve\'s pages', lit: true }, 'for study'] });
        } },
      { at: T.terms, name: 'its terms forbid bulk copying: the padlock closes on the shelf; the repository folder holds none of its frames', in: 'cut', push: { from: 1.0, to: 1.03, x: 960, y: 560 },
        draw(c) {
          MKB.bg(c, '#E9DCC4'); const g = c.g, t = c.t;
          const lk = seg(t, T.terms + 0.2, T.terms + 0.7, 'outCubic'), sh = seg(t, T.none - 0.25, T.none + 0.05);
          MKB.shelf(g, 110, 210, 1150, 740, { sign: 'STILLSLAB', lock: lk, lockShut: sh });
          const fk = MKB.slide(t, T.none, 0.45, 80);
          if (fk.on) { g.save(); g.globalAlpha *= fk.a; g.translate(0, fk.d);
            MKB.rr(g, 1380, 360, 420, 300, 18); MKB.ink(g, '#F2C14E', 4.6); MKB.rr(g, 1380, 320, 180, 70, 14); MKB.ink(g, '#F2C14E', 4.6); MKB.rr(g, 1380, 370, 420, 290, 18); MKB.ink(g, '#F7D57A', 4.6);
            MKB.text(g, 'REPOSITORY', 1590, 480, { px: 46, weight: 900, color: '#6B4A35' }); MKB.text(g, '0 frames', 1590, 570, { px: 56, weight: 900, color: '#D9443B' }); g.restore(); }
        } },
      { at: T.copy, name: 'Copy this: the bell\'s sheet with its printed labels is cropped to its one view; the labels fall away', in: 'cut',
        draw(c) {
          MKB.bg(c, BG2); const g = c.g, t = c.t;
          const x = 346, y = 60, w = 1228, h = 685, u = seg(t, T.crop - 0.1, T.crop + 1.2, 'inOutCubic'), sw = seg(t, T.crop + 1.2, T.crop + 1.7);
          // the crop frame closes on the hero view (the left of the sheet); the rest dims; then the actual crop file
          const cx = lerp(x, x + 0.02 * w, u), cy = lerp(y, y + 0.1 * h, u), cw = lerp(w, 0.47 * w, u), ch = lerp(h, 0.82 * h, u);
          MKB.photo(g, 'b_bell_sheet', x, y, w, h, { border: 10, a: 1 - sw });
          LABELS.forEach(([lb, fx, fy], i) => { if (t < T.crop + 0.4 + i * 0.12 || sw >= 1) return;   // where a label has fallen, the sheet's own grey is left
            g.save(); g.globalAlpha *= 1 - sw; g.font = '800 30px ' + MKB.FONT; const tw = g.measureText(lb).width + 33; MKB.rr(g, x + fx * w - tw / 2, y + fy * h - 23, tw, 46, 12); g.fillStyle = '#9B9B9B'; g.fill(); g.restore(); });
          if (u > 0) { g.save(); g.globalAlpha *= (1 - sw) * 0.62 * u; g.fillStyle = '#10141A'; g.beginPath(); g.rect(x, y, w, h); g.rect(cx + cw, cy, -cw, ch); g.fill('evenodd'); g.restore();
            g.save(); g.globalAlpha *= 1 - sw; g.lineWidth = 8; g.strokeStyle = '#EC9547'; g.setLineDash([24, 12]); g.strokeRect(cx, cy, cw, ch); g.setLineDash([]); g.restore(); }
          // the sheet's own printed labels: each covered exactly by a chip, which then falls away
          LABELS.forEach(([lb, fx, fy], i) => {
            const d = Math.max(0, t - (T.crop + 0.4 + i * 0.12)), dy = 1400 * d * d, a = clamp(1 - d * 1.2, 0, 1) * (1 - sw); if (a <= 0) return;
            g.save(); g.globalAlpha *= a; g.translate(x + fx * w, y + fy * h + dy); g.rotate(d * (i % 2 ? 1.2 : -1.2)); MK.chip(g, lb, 0, 0, { px: 30, color: '#5B616C' }); g.restore(); });
          if (sw > 0) { MKB.photo(g, 'b_bell_crop', cx, cy, cw, ch, { border: 12, a: sw }); g.save(); g.globalAlpha *= sw; MK.chip(g, 'WHAT THE TAKE GETS', 1330, 420, { px: 48, color: '#EC9547' }); g.restore(); }   // the crop file where the crop frame closed; its chip 70 px clear of it
          MK.copyCard(c, 'Attach only what the shot needs: crop to that one thing.', T.copy, T.next);
        } },
    ],
  });
})();
