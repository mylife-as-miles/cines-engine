/* C07 · THE EDIT, AND THE REVIEW ("Join the clips" to "eight and a half minutes")
   The review: three fresh reviewers (small Claude Code windows, never faces) slide in at right as the voice names them; the
   finished cut sits on the dark monitor at left, on its old last frame; the Picture reviewer's window gets a red FAIL stamp at
   "failed it". (Earlier shot: the join and the colour fix. Later shots: the old ending plays, the held frame, the push-ins,
   the loudness meter, the clock.) */
(function () {
  'use strict';
  MK.addClips({ omc_old_cut: { src: 'out/media/film/OMC_beat1_before_recut.mp4' } });
  const { W, Wend } = FILM.from(FILM.W('Join the clips'));
  const { seg } = FILM;
  const T = { open: W('Join the clips'), three: W('Then three agents'), picture: W('one for the picture'), sound: W('one for the sound'),
    entry: W('one for the entry text'), judged: W('The picture reviewer'), failed: W('failed it'), last: W('In the last second') };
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
  FILM.seq({
    id: 'C07', title: 'The edit, and the review', chapter: 'The edit, and the review', from: T.open,
    sound(S) { REV.forEach(([, t], i) => S.cue('card_land_' + (1 + i), t + 0.1, { x: RX })); S.cue('stamp_yes', T.failed + 0.05, { x: RX }); },
    shots: [
      { at: T.three, name: 'three reviewers slide in as they are named; the cut on the monitor at its old last frame; FAIL lands on Picture', in: { type: 'cut' },
        clips: [{ name: 'omc_old_cut', rect: MON, srcIn: 43.4, audio: false, poster: 'omc_old_end', to: 0.01, hold: 'omc_old_end' }],
        draw(c) {
          const t = c.t, g = c.g;
          MKB.bg(c, '#D3E5E2');
          MKC.clip(c, { bezel: 'monitor', stand: true, label: 'THE FIRST CUT' });
          REV.forEach(([role, at], i) => {
            const k = seg(t, at, at + 0.4); if (k <= 0) return; const e = 1 - Math.pow(1 - k, 3);
            g.save(); g.globalAlpha *= Math.min(1, k * 2.5); g.translate((1 - e) * 420, 0);
            MK.reviewer(g, 'r' + i, RX, RY[i], 0.82, { role, px: 48 });
            g.restore();
          });
          stamp(g, 'FAIL', RX, RY[0] - 6, seg(t, T.failed, T.failed + 0.22), '#D9443B');
        } },
    ],
  });
})();
