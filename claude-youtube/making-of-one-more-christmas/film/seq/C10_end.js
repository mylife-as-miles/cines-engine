/* C10 · END CARD ("One More Christmas. A film by Osita Miles.") held through the 8 s end screen to the film's end
   The studio's wall (MK.room, the opening's wall). In the left part: ONE MORE / CHRISTMAS in the lock-up's type (MK.bigText, 900
   weight, the title's yellow) as the voice says it; "a film by Osita Miles" on "A film by"; after the voice, the credits line
   "made with Seedance 2.5 4K / in CapCut Video Studio, / and Claude". Under them the small studio: the author's empty chair, the
   desk with Claude's laptop (Claude Code's window, its orange mark), and you, who wave, glance right towards the end screen, nod.
   The right part is left quiet for YouTube's end-screen elements. A slow linear push keeps the card alive. */
(function () {
  'use strict';
  const { W, Wend } = FILM.from(FILM.W('One More Christmas'));
  const { seg, clamp } = FILM;
  const T = { open: W('One More Christmas'), christmas: W('Christmas'), film: W('A film by'), milesEnd: Wend('Miles') };
  T.made = T.milesEnd + 0.4;
  const INK = '#1c1c1c', BYLINE = '#4A4F59', YELLOW = '#FFE08A', X0 = 110;
  // a line rising into place from t0
  function rise(g, t, t0, fn) { const k = seg(t, t0, t0 + 0.45, 'outCubic'); if (k <= 0) return; g.save(); g.globalAlpha *= clamp(k * 2, 0, 1); g.translate(0, (1 - k) * 30); fn(); g.restore(); }
  // Claude's laptop screen: Claude Code's window in miniature, its orange mark and a few working rows (no lettering at this size)
  function claudeScreen(g, r) {
    g.fillStyle = '#1F232B'; g.fillRect(r.x, r.y, r.w, r.h);
    g.fillStyle = '#343A45'; g.fillRect(r.x, r.y, r.w, r.h * 0.18);
    ['#E5675C', '#EDB549', '#6CC072'].forEach((c, i) => { g.beginPath(); g.arc(r.x + 14 + i * 13, r.y + r.h * 0.09, 4, 0, 7); g.fillStyle = c; g.fill(); });
    [[0.36, 0.55, '#EC9547'], [0.56, 0.4, '#7E8896'], [0.76, 0.62, '#EC9547']].forEach(([v, len, mark]) => {
      g.beginPath(); g.arc(r.x + 20, r.y + r.h * v, 5, 0, 7); g.fillStyle = mark; g.fill();
      MK.rr(g, r.x + 34, r.y + r.h * v - 4, r.w * len, 8, 4); g.fillStyle = '#C9D1DC'; g.fill(); });
  }

  FILM.seq({
    id: 'C10', title: 'End card', chapter: 'End card', from: T.open,
    sound(S) { S.cue('card_land_1', T.open + 0.05, { x: 400 }); S.cue('soft_ding', T.made, { x: 400 }); },
    shots: [
      { at: T.open, name: 'end card: ONE MORE CHRISTMAS, "a film by Osita Miles", the credits line, over the small studio (the empty chair, Claude\'s laptop, you); the right part quiet for YouTube',
        in: { type: 'cut' }, push: { from: 1.0, to: 1.012, x: 400, y: 540, ease: 'linear' },
        draw(c) {
          const g = c.g, t = c.t, lt = t - T.open;
          MK.room(c);
          rise(g, t, T.open, () => MK.bigText(g, 'ONE MORE', X0, 215, { px: 112, color: YELLOW, align: 'left' }));
          rise(g, t, T.christmas, () => MK.bigText(g, 'CHRISTMAS', X0, 332, { px: 112, color: YELLOW, align: 'left' }));
          rise(g, t, T.film, () => MKC.text(g, 'a film by Osita Miles', X0, 418, { px: 56, weight: 800, color: BYLINE }));
          ['made with Seedance 2.5 4K', 'in CapCut Video Studio,', 'and Claude'].forEach((s, i) =>
            rise(g, t, T.made + i * 0.3, () => MKC.text(g, s, X0, 500 + i * 58, { px: 48, weight: 700, color: BYLINE })));
          // the small studio: the author's empty chair, the desk with Claude's laptop, you
          MK.chair(g, 175, 1000, 0.42, {});
          MK.desk(g, 290, 880, 270, 1000);
          MK.laptop(g, 425, 880, 210, { content: claudeScreen });
          const wave = (lt > 3.9 && lt < 5.3) || (lt > 7.2 && lt < 8.1), glance = lt > 8.8 && lt < 10.2;
          c.fig('hero', Object.assign({ x: 665 + 3 * Math.sin(lt * 0.6), y: 1000, s: 0.42, face: -1, pose: wave ? 'wave' : 'stand', phase: lt * (lt > 7 ? 1.1 : 1.5),
            look: glance ? [-1, -0.1] : lt < 3.6 ? [1, -0.6] : [0.1, 0.2], turn: glance ? -0.45 : lt < 3.6 ? 0.35 : 0.05 * Math.sin(lt * 0.9),
            nod: FILM.nod(lt, [1.9, 10.6]) * 0.5, dy: -FILM.breath(t, 6), blinks: [T.open + 1.2, T.open + 3.4, T.open + 6.3, T.open + 9.2] },
            wave ? { expr: 'happy' } : MKC.MOODS.smile));
        } },
    ],
  });
})();
