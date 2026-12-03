/* C08 · THE AUTEUR PROMPT ("Every take is driven" to "section by section")
   The author's template opens as a document with its sixteen real sections; each lights as the voice names it, and beside it
   the real words: the header rule, Q13C's scene intent, the locks' four parts, Serath's voice paragraph pasted unchanged into
   five prompts, the shot tags, the template's own FINAL STATE line. Then Q13C as sent scrolls in a terminal beside its take
   (picture only), which plays to its last frame; its FINAL STATE, enlarged, equals that last frame: a picture, not a feeling;
   thirty prompt files fill, each FINAL STATE red; the template drops back on the desk; prompt and template tick down side by
   side, and the prompt's FINAL STATE gets the cross. */
(function () {
  'use strict';
  const F = '../../ai-film/the-weight-of-heaven/';
  MK.add({ b_q13c_first: 'out/media/b/q13c_first.jpg', b_q13c_last: 'out/media/b/q13c_last.jpg' });
  MK.addClips({ b_q13c_t1: { src: F + 'out/takes/Q13C_t1.mp4' } });
  const { W, Wend } = FILM.from(FILM.W('every take is driven'));
  const { seg, clamp, lerp } = FILM;
  const T = {
    open: W('every take is driven'), auteur: W('the auteur video prompt'), first: W('its first rule'), generic: W('no generic prose'), names: W('every line names'),
    intent: W('it opens with'), locks: W('then locks'), who: W('who each person'), wear: W('what they wear'), where: W('where everything stands'),
    voice: W('each speakers voice'), pasted: W('pasted unchanged'), shot: W('then every shot'), ends: W('down to how it ends'), last: W('and last the feeling'),
    sent: W('heres one as sent'), hand: W('a gloved hand'), image: W('one image'), five: W('five seconds'), right: W('it came back right'),
    look: W('but look at its'), picture: W('it describes a picture'), feeling: W('not a feeling'), drift: W('that drift ran'), thirty: W('thirty prompts'),
    pastedBack: W('then osita pasted'), still: W('are you still using'), copy: W('copy this'), section: W('section by section'),
  };
  T.next = FILM.W('nothing is generated before');
  const BG = '#E8D6F2', BG2 = '#EFE2F6';
  const SECTIONS = ['TITLE AND REFERENCES', 'MODE LINE', 'SCENE INTENT', 'GLOBAL LOCKS', 'MOVIE COLOR', 'VOICE DNA (immutable)', 'AUDIO DESIGN', 'FIRST-FRAME ANCHOR',
    'SHOT-BY-SHOT BREAKDOWN', 'PERFORMANCE ARC', 'THEMATIC / SYMBOLIC LOGIC', 'PHYSICS LOCKS', 'AUDIO LOCKS', 'CONTINUITY LOCKS', 'GENERATION PRIORITY ORDER', 'FINAL STATE'];
  // Q13C as sent (prompts/sent/Q13C_v2.txt), wrapped for the terminal
  const Q13C = ['# AUTEUR VIDEO PROMPT', '## THE WEIGHT OF HEAVEN — Q13C', '   THE HALL · THE GLOVED HAND', 'References: @Image 1 — first frame:', '  the shard on the last sheet,', '  the lamp beside it',
    'Reference mode · 5 s · 1 shot · 2.35:1', '', '## SCENE INTENT', 'A woman in white gloves picks up a', 'broken piece of grey rock from a sheet', 'of paper on the floor and takes it', 'away with her. One held shot.', '',
    '## GLOBAL LOCKS', 'Character identity — one hand only', 'is seen: a woman\'s left hand in a thin', 'white cloth dress glove ...', '', '## MOVIE COLOR', '## VOICE DNA (immutable)', 'No voice.', '## AUDIO DESIGN',
    'Lamp hiss. Cloth on stone; stone', 'leaving paper. Quiet room.', '## FIRST-FRAME ANCHOR', '## SHOT-BY-SHOT BREAKDOWN', '[TIME] 0.0–5.0 s', '[CAM] close, 50 mm ... holds still',
    '[ACT] ... By 2.4 s she has it ...', '[STATE OUT] The sheet without the', 'rock; the lamp.', '## PERFORMANCE ARC', '## PHYSICS LOCKS', '## AUDIO LOCKS', '## CONTINUITY LOCKS', '## GENERATION PRIORITY ORDER', '## FINAL STATE',
    'The sheet without the rock, the lamp', 'beside it, as in the last second of', 'the shot.'];
  // the thirty prompts sent from Q05 on, each with a picture for a FINAL STATE (prompts/sent/)
  const DRIFT = ['Q05', 'Q06', 'Q07', 'Q07P', 'Q07R', 'Q08A v1', 'Q08A v2', 'Q08B v1', 'Q08B v2', 'Q09 v1', 'Q09 v2', 'Q10 v1', 'Q10 v2', 'Q11H v1', 'Q11H v2', 'Q11',
    'Q12A', 'Q12B', 'Q13A', 'Q13B', 'Q13C', 'Q14A', 'Q14B ff', 'Q14B ref', 'Q14C', 'Q14D', 'Q14E', 'Q15A', 'Q15B', 'Q15C'];
  const SERATH = 'SERATH: The high speech of Orison: a soft, unplaced Received Pronunciation, older and gentler than a modern one, with no regional mark. A woman of fifty-five with a low alto, warm but closed, a little grain at the bottom of the range.';

  // the template as a document (left), its lit section, and a callout card of real words (right)
  function template(c, lit, o) {
    o = o || {}; const g = c.g; MK.doc(g, o.x || 100, o.y || 80, 760, 930, { title: 'AUTEUR VIDEO PROMPT', rows: SECTIONS, lit, rowH: 50, done: o.done });
    if (o.titleLit) { g.save(); g.globalAlpha *= o.titleLit; MKB.rr(g, (o.x || 100) - 8, (o.y || 80) - 8, 776, 112, 22); g.lineWidth = 8; g.strokeStyle = '#EC9547'; g.stroke(); g.restore(); }
  }
  function callout(c, t0, head, lines, o) {
    o = o || {}; const g = c.g, sl = MKB.slide(c.t, t0, 0.45, 90); if (!sl.on) return; const x = o.x || 960, y = (o.y || 130) + sl.d, w = o.w || 880, px = o.px || 46;
    const body = []; for (const ln of lines) body.push(...MKB.wrap(g, ln, w - 90, px, 700));
    const h = o.h || 150 + body.length * px * 1.32;
    g.save(); g.globalAlpha *= sl.a; MKB.rr(g, x + 12, y + 14, w, h, 22); g.fillStyle = 'rgba(28,28,28,0.18)'; g.fill(); MKB.rr(g, x, y, w, h, 22); MKB.ink(g, '#FFFFFF', 4.6);
    MKB.text(g, head, x + 45, y + 70, { px: 60, weight: 900, align: 'left', color: o.headColor || '#C0562A', maxW: w - 90 });
    body.forEach((ln, i) => MKB.text(g, ln, x + 45, y + 150 + i * px * 1.32, { px, weight: 700, align: 'left', color: '#2D3340', font: o.mono ? MKB.MONO : undefined }));
    g.restore(); return { x, y, w, h };
  }
  const watcher = (c, o) => MKB.hero(c, Object.assign({ x: 1740, y: 1050, s: 0.42, face: -1, pose: 'think', expr: 'neutral', look: [1, -0.3], turn: 0.5 }, o || {}));

  FILM.seq({
    id: 'C08', title: 'The auteur prompt', chapter: 'The auteur prompt', from: T.open,
    sound(S) {
      S.cue('unroll', T.open + 0.3, { x: 500 }); S.cue('click', T.intent, { x: 500 }); S.cue('click', T.locks, { x: 500 }); S.cue('click', T.voice, { x: 500 });
      S.cue('stamp', T.pasted + 0.3, { x: 1300 }); S.cue('click', T.shot, { x: 500 }); S.cue('click', T.last, { x: 500 });
      S.cue('typing', T.sent, { x: 500 }); S.cue('ding', T.right + 0.1, { x: 1400 }); S.cue('paper_flurry', T.drift, { x: 960 }); S.cue('thud', T.pastedBack + 0.6, { x: 960 });
      S.cue('check', T.section, { x: 960 });
    },
    shots: [
      { at: T.open, name: 'the template opens: sixteen sections; you look it over', in: { type: 'wipe', dir: 'right' }, push: { from: 1.0, to: 1.04, x: 600, y: 520 },
        draw(c) {
          MKB.bg(c, BG); const g = c.g, t = c.t; const sl = MKB.slide(t, T.open + 0.2, 0.5, 120);
          g.save(); g.globalAlpha *= sl.a; g.translate(0, sl.d); template(c, -1); g.restore();
          MKB.hero(c, { x: 1400, y: 1020, s: 0.64, face: -1, pose: t > T.auteur ? 'point' : 'stand', expr: 'happy', look: [1, -0.2], turn: 0.45 });
          STAGE.chapterCard(c, T.open + 0.05, T.open + 2.0, 'The auteur prompt', { x: 1360, y: 230, scale: 0.6 });
        } },
      { at: T.first, name: 'its first rule, from the template\'s header: never generic prose', in: 'cut', push: { from: 1.0, to: 1.03, x: 1300, y: 400 },
        draw(c) {
          MKB.bg(c, BG2); const t = c.t; template(c, -1, { titleLit: seg(t, T.first, T.first + 0.3) });
          callout(c, T.generic - 0.3, 'NEVER GENERIC', ['Never generic prompt prose: every line names this film\'s people, places, objects, light and sound.'], { px: 48 });
          watcher(c);
        } },
      { at: T.intent, name: 'SCENE INTENT lights; Q13C\'s own', in: 'cut', push: { from: 1.0, to: 1.03, x: 500, y: 300 },
        draw(c) { MKB.bg(c, BG2); template(c, 2); callout(c, T.intent + 0.1, 'SCENE INTENT', ['A woman in white gloves picks up a broken piece of grey rock from a sheet of paper on the floor and takes it away with her.'], { px: 46 }); watcher(c); } },
      { at: T.locks, name: 'GLOBAL LOCKS lights: its four parts', in: 'cut', push: { from: 1.0, to: 1.03, x: 1300, y: 500 },
        draw(c) {
          MKB.bg(c, BG2); const g = c.g, t = c.t; template(c, 3);
          const r = callout(c, T.locks + 0.1, 'GLOBAL LOCKS', [], { h: 540 });
          [['Character identity', T.who], ['Wardrobe override', T.wear], ['Location continuity', T.where], ['Props and their state', T.where + 0.5]].forEach(([s, t0], i) => {
            const k = MKB.slide(t, t0 - 0.1, 0.35, 60); if (!k.on || !r) return; g.save(); g.globalAlpha *= k.a; MK.chip(g, s, r.x + 45, r.y + 180 + i * 100 + k.d * 0.3, { px: 46, align: 'left', color: '#3A8594' }); g.restore(); });
          watcher(c, { look: [1, 0], turn: 0.4 });
        } },
      { at: T.voice, name: 'VOICE DNA (immutable) lights: Serath\'s paragraph (Q11 as sent), pasted unchanged into five prompts', in: 'cut', push: { from: 1.0, to: 1.03, x: 1300, y: 420 },
        draw(c) {
          MKB.bg(c, BG2); const g = c.g, t = c.t; template(c, 5);
          callout(c, T.voice + 0.1, 'VOICE DNA', [SERATH], { px: 40, h: 560, headColor: '#3A8594' });
          ['Q10', 'Q11', 'Q12A', 'Q12B', 'Q13B'].forEach((n, i) => { const k = seg(t, T.pasted + i * 0.28, T.pasted + 0.3 + i * 0.28, 'outCubic'); if (k <= 0) return;
            const x = 990 + i * 172, y = 760 + (1 - k) * 60; g.save(); g.globalAlpha *= k; MKB.rr(g, x, y, 150, 190, 12); MKB.ink(g, '#FFFFFF', 4);
            g.fillStyle = '#C9D1DC'; for (let l = 0; l < 4; l++) g.fillRect(x + 20, y + 80 + l * 22, 110 - (l % 2) * 30, 10); g.fillStyle = '#9CC9CF'; g.fillRect(x + 20, y + 76, 110, 54);
            MKB.text(g, n, x + 75, y + 42, { px: 40, weight: 900 }); g.restore(); });
        } },
      { at: T.shot, name: 'SHOT-BY-SHOT BREAKDOWN lights with its tags; then the locks and the priority order', in: 'cut', push: { from: 1.0, to: 1.03, x: 1300, y: 420 },
        draw(c) {
          MKB.bg(c, BG2); const g = c.g, t = c.t;
          const lock = seg(t, T.ends, T.ends + 1.2), lit = lock <= 0 ? 8 : [11, 12, 13, 14][Math.min(3, Math.floor(lock * 4))];
          template(c, lit);
          const r = callout(c, T.shot + 0.1, 'EVERY SHOT', [], { h: 560, headColor: '#3A8594' });
          ['[TIME]', '[CAM]', '[BLOCK]', '[ACT]', '[DIALOGUE]', '[SFX]', '[STATE OUT]'].forEach((tag, i) => { const k = MKB.slide(t, T.shot + 0.4 + i * 0.3, 0.3, 40); if (!k.on || !r) return;
            g.save(); g.globalAlpha *= k.a; MK.chip(g, tag, r.x + 60 + (i % 2) * 400, r.y + 180 + Math.floor(i / 2) * 105 + k.d * 0.3, { px: 46, align: 'left', color: i === 6 ? '#EC9547' : '#2D3340', weight: 800 }); g.restore(); });
          watcher(c);
        } },
      { at: T.last, name: 'FINAL STATE lights: the template asks for a feeling', in: 'cut', push: { from: 1.0, to: 1.04, x: 500, y: 900 },
        draw(c) { MKB.bg(c, BG2); template(c, 15); callout(c, T.last + 0.1, 'FINAL STATE', ['The exact emotional feeling the generation must leave behind, in one or two sentences.'], { px: 48 }); watcher(c, { expr: 'happy' }); } },
      { at: T.sent, name: 'Q13C as sent scrolls in a terminal; its take plays beside it to the last frame (picture only)', in: { type: 'wipe', dir: 'right' },
        clips: [{ name: 'b_q13c_t1', rect: [1000, 240, 860, 375], srcIn: 0.0, audio: false, from: 0.9 }],
        draw(c) {
          MKB.bg(c, '#2E3440'); const g = c.g, t = c.t;
          const sc = Math.floor(clamp((t - T.sent - 0.3) * 4.2, 0, Q13C.length - 16));
          MK.term(g, 60, 100, 880, 880, { title: 'Q13C · as sent', px: 30, lines: Q13C.slice(sc, sc + 16).map(s => ({ text: s, color: s.startsWith('##') || s.startsWith('#') ? '#F2C37A' : '#E8ECF2' })) });
          MKB.clip(c, c.shot.clips[0], t > T.sent + 0.9 + 5.0 ? 'b_q13c_last' : 'b_q13c_first', { bezel: 'frame' });
          [['1 IMAGE', T.image, 1180], ['5 s', T.five, 1430], ['TAKE 1', T.right, 1660]].forEach(([s, t0, x]) => { const k = MKB.slide(t, t0, 0.35, 50); if (k.on) { g.save(); g.globalAlpha *= k.a; MK.chip(g, s, x, 760 + k.d, { px: 50, color: s === 'TAKE 1' ? '#4FA866' : '#3A8594' }); g.restore(); } });
          if (t > T.right + 0.3) MKB.icon(g, 'check', 1830, 760, 1.0);
        } },
      { at: T.look, name: 'its last section, enlarged, beside the last frame: a picture, not a feeling', in: 'cut', push: { from: 1.0, to: 1.04, x: 960, y: 420 },
        draw(c) {
          MKB.bg(c, BG); const g = c.g, t = c.t;
          MKB.rr(g, 80, 160, 880, 520, 22); MKB.ink(g, '#1F232B', 4.6);
          MKB.text(g, '## FINAL STATE', 130, 240, { px: 52, weight: 700, font: MKB.MONO, align: 'left', color: '#F2C37A' });
          ['The sheet without the rock,', 'the lamp beside it, as in the', 'last second of the shot.'].forEach((ln, i) => MKB.text(g, ln, 130, 340 + i * 72, { px: 46, weight: 600, font: MKB.MONO, align: 'left', color: '#E8ECF2' }));
          const sl = MKB.slide(t, T.look + 0.6, 0.4, 60);
          MKB.text(g, '=', 1040, 420, { px: 130, weight: 900, color: '#FFFFFF', outline: true, a: sl.a });
          MKB.photo(g, 'b_q13c_last', 1130, 260 + sl.d, 720, 314, { rot: 1.5, a: sl.a });
          const a = MKB.slide(t, T.picture + 0.2, 0.35, 40), b = MKB.slide(t, T.feeling, 0.35, 40);
          if (a.on) { g.save(); g.globalAlpha *= a.a; MKB.icon(g, 'check', 1260, 790, 1.0); MKB.text(g, 'a picture', 1310, 792, { px: 56, weight: 900, align: 'left' }); g.restore(); }
          if (b.on) { g.save(); g.globalAlpha *= b.a; MKB.icon(g, 'cross', 1260, 900, 1.0); MKB.text(g, 'a feeling', 1310, 902, { px: 56, weight: 900, align: 'left', color: '#D9443B' }); g.restore(); }
        } },
      { at: T.drift, name: 'thirty prompts from Q05 on, each FINAL STATE a picture: the files fill, each with its red line', in: { type: 'slide', dir: 'up' }, push: { from: 1.0, to: 1.03, x: 960, y: 500 },
        draw(c) {
          MKB.bg(c, BG2); const g = c.g, t = c.t; let n = 0;
          DRIFT.forEach((nm, i) => { const k = seg(t, T.drift + 0.1 + i * 0.065, T.drift + 0.35 + i * 0.065, 'outCubic'); if (k <= 0) return; n++;
            const x = 90 + (i % 6) * 250, y = 100 + Math.floor(i / 6) * 170 + (1 - k) * 30;
            g.save(); g.globalAlpha *= clamp(k * 2, 0, 1); MKB.rr(g, x, y, 220, 140, 12); MKB.ink(g, '#FFFFFF', 3.4);
            MKB.text(g, nm, x + 110, y + 48, { px: 40, weight: 900, maxW: 200 }); g.fillStyle = '#D9443B'; MKB.rr(g, x + 20, y + 92, 180, 22, 8); g.fill(); g.restore(); });
          MKB.text(g, String(n), 1690, 420, { px: 200, weight: 900, color: '#FFFFFF', outline: true });
          MKB.text(g, 'prompts', 1690, 560, { px: 56, weight: 900, color: '#2D3340' });
        } },
      { at: T.pastedBack, name: 'the template drops back onto the desk in front of Claude; you wait, arms folded', in: 'cut', push: { from: 1.0, to: 1.04, x: 960, y: 560 },
        draw(c) {
          c.impact(T.pastedBack + 0.6, 0.3, 8); MKB.bg(c, BG); const g = c.g, t = c.t;
          g.fillStyle = '#B98A5E'; g.fillRect(0, 820, 1920, 260); g.beginPath(); g.moveTo(0, 820); g.lineTo(1920, 820); g.lineWidth = 4.6; g.strokeStyle = MKB.INK; g.stroke();
          MK.term(g, 140, 170, 820, 560, { title: 'Claude Code', px: 38, typed: (t - T.pastedBack - 0.9) * 26, cursor: true, lines: ['> Are you still using', '  this my prompt!?', 'Checking every prompt', 'against the template...'] });
          const k = seg(t, T.pastedBack + 0.2, T.pastedBack + 0.6, 'inQuad');
          g.save(); g.translate(1010, lerp(-700, 0, k)); g.rotate(-0.05); MK.doc(g, 0, 300, 630, 600, { title: 'AUTEUR VIDEO PROMPT', rows: SECTIONS.slice(0, 9), rowH: 50 }); g.restore();
          MKB.hero(c, { x: 1760, y: 1040, s: 0.6, face: -1, pose: 'arms_folded', expr: 'firm', look: [1, 0.2], turn: 0.4 });
        } },
      { at: T.copy, name: 'Copy this: the prompt and the template side by side; the sixteen sections tick down both; the prompt\'s FINAL STATE fails', in: { type: 'wipe', dir: 'right' },
        draw(c) {
          MKB.bg(c, BG2); const g = c.g, t = c.t;
          const n = Math.floor(clamp((t - T.copy - 0.6) / 2.6, 0, 1) * 16 + 1e-6);
          [['TEMPLATE', 90, '#3A8594'], ['Q13C AS SENT', 990, '#2D3340']].forEach(([title, x, col], j) => {
            MKB.rr(g, x, 40, 840, 760, 18); MKB.ink(g, '#FFFFFF', 4.6); MKB.rr(g, x, 40, 840, 84, 18); MKB.ink(g, col, 4.6); MKB.text(g, title, x + 420, 84, { px: 50, weight: 900, color: '#FFFFFF' });
            SECTIONS.forEach((s, i) => { const y = 150 + i * 40, done = i < n, bad = j === 1 && i === 15;
              if (done && bad) { MKB.rr(g, x + 14, y - 4, 812, 38, 8); g.fillStyle = '#FBD5D2'; g.fill(); }
              MKB.text(g, s, x + 40, y + 16, { px: 30, weight: 800, align: 'left', color: '#2D3340', maxW: 680 });
              if (done) MKB.icon(g, bad ? 'cross' : 'check', x + 790, y + 15, 0.5); });
          });
          MK.copyCard(c, 'Check every prompt against the template, section by section.', T.copy, T.next);
        } },
    ],
  });
})();
