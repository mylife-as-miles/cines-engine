/* C00 · COLD OPEN (no voice: from 0 to the first spoken word, "Two films")
   Five real cuts, full frame, straight cuts, alternating the two films, opening on sound: Stan gives Chaz the finger without
   looking up (the D-Word's own sound), the cathedral and its bell (The Weight of Heaven, picture only: the camera tilts up past the
   raised arms to the bell, 13.1 s in, a shot that moves; cut v32's montages carry
   an uncleared song; the mix lays the film's own made sound under it, audio/sound_map.json "made_sound"), "Jesus Christ.
   That's depressing." (own sound), the fleet over the plain (picture only, its made sound), Stan's "I don't know." (own sound).
   Then the title lands on the studio wall, in the room chapter 1 opens in (MKA.openingRoom: the same chair, desk and you), and
   holds 2.2 s. The cut points are counted back from "Two films", so the title always ends on the first word. In and out
   points checked on frames and on the sound's loudness (tools/media/a.sh stills): the finger is up 83.0-83.9 s (its shot runs
   81.75-85.38); "Jesus Christ." 263.60-264.55, "That's depressing." 265.20-266.15 (the source cuts at 266.21); "I don't know."
   440.55-441.00 (Stan's close-up runs 437.88-442.67). Every spoken clip starts and ends between words. The bell's tilt plays
   13.10-14.75 s of cut v32, inside its shot (12.96-16.25). */
(function () {
  'use strict';
  const { W } = FILM.from(0);
  const E = W('Two films');            // the first spoken word: the cold open ends here
  const DW = '../../ai-film/d-word/out/cuts/D-WORD_final_v4_old-voices.mp4';
  const WOH = '../../ai-film/the-weight-of-heaven/out/review/film_v32a_full.mp4';
  MK.addClips({ a_dw_final: { src: DW }, a_woh_v32: { src: WOH } });
  MK.add({
    a_c00_bell: 'out/media/a/c00_bell.jpg', a_c00_finger: 'out/media/a/c00_finger.jpg', a_c00_fleet: 'out/media/a/c00_fleet.jpg',
    a_c00_depress: 'out/media/a/c00_depress.jpg', a_c00_dontknow: 'out/media/a/c00_dontknow.jpg',
  });
  // the cuts, counted back from the first word (seconds): each clip ends where the next begins
  const T = { title: E - 2.2, dontknow: E - 3.4, fleet: E - 4.9, depress: E - 7.7, cathedral: E - 9.35, start: 0 };
  // the finger's clip ends at 84.70 s in the film (0.8 s after the finger drops), whatever the opening's length
  const FINGER_IN = 84.70 - (T.cathedral - T.start);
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
      clipShot(T.start, 'D-Word: Stan gives Chaz the finger without looking up (own sound)', { name: 'a_dw_final', rect: FULL, srcIn: FINGER_IN, audio: true, gain: -2 }, 'a_c00_finger'),
      clipShot(T.cathedral, 'WoH: the cathedral: the tilt up past the raised arms to the bell (picture only; its made sound in the mix)', { name: 'a_woh_v32', rect: SCOPE, srcIn: 13.1, audio: false }, 'a_c00_bell', true),
      clipShot(T.depress, 'D-Word: "Jesus Christ. That\'s depressing." (own sound)', { name: 'a_dw_final', rect: FULL, srcIn: 263.38, audio: true, gain: -2 }, 'a_c00_depress'),
      clipShot(T.fleet, 'WoH: the fleet over the plain (picture only; its made sound in the mix)', { name: 'a_woh_v32', rect: SCOPE, srcIn: 289.2, audio: false }, 'a_c00_fleet', true),
      clipShot(T.dontknow, 'D-Word: Stan, "I don\'t know." (own sound)', { name: 'a_dw_final', rect: FULL, srcIn: 440.05, audio: true, gain: -2 }, 'a_c00_dontknow'),
      { at: T.title, name: 'the title lands on the studio wall, in chapter 1\'s room (the chair, the desk, you)', in: { type: 'cut' }, push: { from: 1.0, to: 1.03, x: 960, y: 480 },
        draw(c) {
          const t = c.t;
          MKA.openingRoom(c, { hero: { look: [0.5, -0.9], turn: 0.3, blinks: [T.title + 1.3] } });
          MKA.title(c, T.title, 1);
        } },
    ],
  });
})();
