/* C04 · TWELVE REFERENCE SHEETS ("Before any footage" to "by hand")
   The corkboard fills with the twelve clean sheets on cream prints, a row a group, each row's name landing as the voice names
   it: characters, places, props. A slow push in. (Later shots: the credit meter, the line-up's heights, the paste-back, the
   hall's steps, the decision on the chair.) */
(function () {
  'use strict';
  const S = 'out/media/omc/sheets/';
  const ROWS = [
    ['4 CHARACTERS', ['C00_lineup', 'C01_gingerbread_sheet', 'C02_reindeer-officers_sheet', 'C03_reindeer-child_sheet']],
    ['4 PLACES', ['E01_village-side-street', 'E02_bakery-window', 'E03_gate-and-hall-exterior', 'E04_banquet-hall-interior']],
    ['4 PROPS', ['P01_platter-and-picture-card', 'P02_red-gift', 'P03_chair', 'P04_cookies-and-bite']],
  ];
  const media = {}; for (const [, ids] of ROWS) for (const id of ids) media['omc_s_' + id] = S + id + '.jpg';
  MK.add(media);
  const { W, Wend } = FILM.from(FILM.W('Before any footage'));
  const { seg } = FILM;
  const T = { open: W('Before any footage'), twelve: W('twelve reference sheets'), chars: W('Four characters'), places: W('four places'), props: W('four props'),
    each: W('Each one made') };
  const ROW_AT = [T.chars, T.places, T.props];
  // the board (screen space) and its prints: four across, a chip above each row
  const BX = 120, BY = 66, BW = 1680, BH = 940, PW = 300, PH = 170, GAPX = 60, ROWH = 300;
  const PX0 = BX + (BW - (4 * PW + 3 * GAPX)) / 2;        // the first print's left edge (screen)
  const rowTop = r => BY + 28 + r * ROWH;                 // a row: its chip (centre at +34), then its prints from +100
  FILM.seq({
    id: 'C04', title: 'Twelve reference sheets', chapter: 'Twelve reference sheets', from: T.open,
    sound(Snd) { Snd.cue('card_land_1', T.chars, { x: 700 }); Snd.cue('card_land_2', T.places, { x: 960 }); Snd.cue('card_land_3', T.props, { x: 1200 }); },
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
        } },
    ],
  });
})();
