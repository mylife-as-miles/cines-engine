/* C00 · COLD OPEN (no voice: from 0 to the first spoken word, "Ninety seconds")
   Four moments of the finished film, full frame, hard cuts, each with the film's own sound and score: the bakery with the
   picture card on the counter, his face at the glass, the gift handed back on the hall steps, him seated beside the child.
   Then the title lands on the studio wall and holds to the first word. Cut points are counted back from the first word, so
   the title always ends on it. Times in the 90 s film (out/media/film/OMC_full_90s.mp4) were read off its frames: the bakery interior from 13.0 s (cut at about 12.9), his face 19.2, the gift 34.4, seated 74.5. */
(function () {
  'use strict';
  const { W } = FILM.from(0);
  const E = W('Ninety seconds');
  MK.addClips({ omc_full: { src: 'out/media/film/OMC_full_90s.mp4' } });
  MK.add({ omc_c00_bakery: 'out/media/omc/f_bakery.jpg', omc_c00_face: 'out/media/omc/f_face_glass.jpg', omc_c00_gift: 'out/media/omc/f_gift.jpg',
    omc_c00_seated: 'out/media/omc/f_seated.jpg' });
  const T = { start: 0, face: E - 7.8, gift: E - 5.4, seated: E - 3.6, title: E - 2.0 };
  const FULL = [0, 0, 1920, 1080];
  const clipShot = (at, name, srcIn, poster) => ({ at, name, in: { type: 'cut' }, bg: '#000',
    clips: [{ name: 'omc_full', rect: FULL, srcIn, audio: true, gain: -3, poster }],
    draw(c) { MKC.clip(c, { bezel: 'none' }); } });
  FILM.seq({
    id: 'C00', title: 'Cold open', chapter: 'Cold open', from: 0,
    sound(S) { S.cue('card_land_1', T.title + 0.12, { x: 960 }); },
    shots: [
      clipShot(T.start, 'the bakery: the baker, the empty platter, the picture card (own sound)', 13.0, 'omc_c00_bakery'),
      clipShot(T.face, 'his face at the glass (own sound)', 19.2, 'omc_c00_face'),
      clipShot(T.gift, 'the gift handed back on the hall steps (own sound)', 34.4, 'omc_c00_gift'),
      clipShot(T.seated, 'seated beside the child (own sound)', 74.5, 'omc_c00_seated'),
      { at: T.title, name: 'the title lands on the studio wall (the chair, the desk, you)', in: { type: 'cut' }, push: { from: 1.0, to: 1.03, x: 960, y: 480 },
        draw(c) { MKA.openingRoom(c, { hero: { look: [0.5, -0.9], turn: 0.3, blinks: [T.title + 1.1] } }); MKA.title(c, T.title, 1); } },
    ],
  });
})();
