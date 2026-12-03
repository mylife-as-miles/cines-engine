/* C00 · COLD OPEN (no voice: from 0 to the first spoken word, "Two films")
   Five real cuts, full frame, straight cuts, alternating the two films: The Weight of Heaven's cathedral and its bell (picture
   only: cut v32's montages carry an uncleared song), Stan's finger without looking up (the D-Word's own sound), the fleet over
   the plain (picture only), "Jesus Christ. That's depressing." and Stan's "I don't know." (their own sound, whole words).
   Then the title lands on the studio wall that chapter 1 opens on. The cut points are counted back from "Two films", so the
   title always ends on the first word. In and out points checked on frames and on the sound's loudness (tools/media/a.sh
   stills; whisper on the clips): finger up 83.0-83.8 s; "Jesus Christ." 263.60-264.70, "That's depressing." 265.20-266.15
   (the source cuts at 266.21); "I don't know." 440.55-440.97 (Stan's close-up runs 437.88-442.67). */
(function () {
  'use strict';
  const { W } = FILM.from(0);
  const E = W('Two films');            // the first spoken word: the cold open ends here
  const DW = '../../ai-film/d-word/out/cuts/D-WORD_final_v4_old-voices.mp4';
  const WOH = '../../ai-film/the-weight-of-heaven/out/review/film_v32a_full.mp4';
  MK.addClips({ a_dw_final: { src: DW }, a_woh_v32: { src: WOH } });
  MK.add({
    a_c00_cathedral: 'out/media/a/c00_cathedral.jpg', a_c00_finger: 'out/media/a/c00_finger.jpg', a_c00_fleet: 'out/media/a/c00_fleet.jpg',
    a_c00_depress: 'out/media/a/c00_depress.jpg', a_c00_dontknow: 'out/media/a/c00_dontknow.jpg',
  });
  // the cuts, counted back from the first word (seconds): each clip ends where the next begins
  const T = { title: E - 1.6, dontknow: E - 3.4, depress: E - 6.25, fleet: E - 8.15, finger: E - 10.0, start: 0 };
  const FULL = [0, 0, 1920, 1080];                 // the D-Word, 16:9, the whole frame
  const SCOPE = [0, 122, 1920, 836];               // The Weight of Heaven, 2.30:1 across the frame, letterboxed
  const clipShot = (at, name, clip, img, black) => ({ at, name, in: { type: 'cut' }, bg: '#000', clips: [clip],
    draw(c) { MKA.clipStill(c, c.shot.clips[0], img, { black, bezel: 'none' }); } });
  FILM.seq({
    id: 'C00', title: 'Cold open', chapter: 'Cold open', from: 0,
    sound(S) {
      S.cue('card_land_1', T.title + 0.12, { x: 960 });
    },
    shots: [
      clipShot(T.start, 'WoH: the cathedral and the bell (picture only)', { name: 'a_woh_v32', rect: SCOPE, srcIn: 5.6, audio: false }, 'a_c00_cathedral', true),
      clipShot(T.finger, 'D-Word: Stan gives Chaz the finger without looking up (own sound)', { name: 'a_dw_final', rect: FULL, srcIn: 82.7, audio: true, gain: -2 }, 'a_c00_finger'),
      clipShot(T.fleet, 'WoH: the fleet over the plain (picture only)', { name: 'a_woh_v32', rect: SCOPE, srcIn: 289.2, audio: false }, 'a_c00_fleet', true),
      clipShot(T.depress, 'D-Word: "Jesus Christ. That\'s depressing." (own sound)', { name: 'a_dw_final', rect: FULL, srcIn: 263.33, audio: true, gain: -2 }, 'a_c00_depress'),
      clipShot(T.dontknow, 'D-Word: Stan, "I don\'t know." (own sound)', { name: 'a_dw_final', rect: FULL, srcIn: 439.35, audio: true, gain: -2 }, 'a_c00_dontknow'),
      { at: T.title, name: 'the title lands on the studio wall', in: { type: 'cut' }, push: { from: 1.0, to: 1.03, x: 960, y: 420 },
        draw(c) { MKA.studio(c); MKA.title(c, T.title, 1); } },
    ],
  });
})();
