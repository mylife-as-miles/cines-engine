/* Style frames for the author (not the film): three looks for the making-of, on the series engine. */
(function () {
  const { W } = FILM.from(0);
  const T = { a: W('This'), b: W('Every'), c: W('Then') };
  FILM.seq({
    id: 'S01', title: 'style frames', chapter: 'style', from: T.a,
    shots: [
      { at: T.a, name: 'A · the studio: a real take on the big screen, Claude at the laptop', push: 1.03,
        draw(c) {
          c.set('plain', { color: '#F4C98E' });
          const g = c.g;
          MK.screen(g, 'woh_fleet', 150, 120, 1100, 479, { bezel: 'cinema', label: 'THE WEIGHT OF HEAVEN · take Q14' });
          MK.term(g, 1330, 140, 470, 330, { title: 'Claude Code', px: 26, lines: ['> claude', 'Reading prompts/Q14.md', 'Package ready: 5 shots,', '8 references, 15 s', 'Waiting for your Go.'] });
          c.fig('hero', { x: 1560, y: 1010, s: 0.52, face: -1, pose: 'explain', expr: 'happy' });
          MK.chip(g, 'cines-engine', 1565, 540, { color: '#EC9547', px: 34 });
        } },
      { at: T.b, name: 'B · the references board: real sheets from both films', push: 1.03,
        draw(c) {
          c.set('plain', { color: '#BFD9D6' });
          MK.cork(c.g, 120, 110, 1220, 800, { items: [
            { img: 'ref_stan', x: 40, y: 60, w: 520, h: 300, rot: -2, label: 'C01 · STAN' },
            { img: 'ref_serath', x: 620, y: 50, w: 540, h: 300, rot: 2, label: 'C01 · SERATH' },
            { img: 'ref_office', x: 60, y: 440, w: 480, h: 270, rot: 1.5, label: 'E01 · OPEN OFFICE' },
            { img: 'ref_cathedral', x: 640, y: 440, w: 480, h: 270, rot: -1.5, label: 'E01 · CATHEDRAL', pin: '#3A8594' },
          ] });
          c.fig('hero', { x: 1620, y: 1000, s: 0.7, face: -1, pose: 'point', expr: 'happy' });
        } },
      { at: T.c, name: 'C · the auteur prompt, section by section, beside the take it made', push: 1.02,
        draw(c) {
          c.set('plain', { color: '#E8D6F2' });
          const k = FILM.clamp((c.st) / 3.2, 0, 1);
          MK.doc(c.g, 110, 70, 760, 940, { title: 'AUTEUR VIDEO PROMPT', typed: 1, lit: Math.min(15, Math.floor(k * 16)), rows: [
            'TITLE AND REFERENCES', 'MODE LINE', 'SCENE INTENT', 'GLOBAL LOCKS', 'MOVIE COLOR', 'VOICE DNA', 'AUDIO DESIGN', 'FIRST-FRAME ANCHOR',
            'SHOT-BY-SHOT BREAKDOWN', 'PERFORMANCE ARC', 'SYMBOLIC LOGIC', 'PHYSICS LOCKS', 'AUDIO LOCKS', 'CONTINUITY LOCKS', 'PRIORITY ORDER', 'FINAL STATE'], rowH: 51 });
          MK.screen(c.g, 'woh_chalk', 980, 180, 840, 366, { bezel: 'monitor', stand: true, label: 'the take it made' });
          MK.bigText(c.g, '16 sections', 1400, 900, { px: 88, color: '#FFE3B8' });
        } },
    ],
  });
})();
