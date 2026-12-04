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
  MK.add({ b_q13c_first: 'out/media/b/q13c_first.jpg', b_q13c_last: 'out/media/b/q13c_last.jpg', b_serath_face8: 'out/media/b/serath_face.jpg', b_sheet1_8: 'out/media/b/sheet_C01_serath.jpg',
    b_hall_ref8: 'out/media/b/refs/ENV_E09_treaty-house-hall.jpg', b_shard_ref8: 'out/media/b/refs/PROP_P05_the-shard.jpg' });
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
    'SHOT-BY-SHOT BREAKDOWN', 'PERFORMANCE ARC', 'THEMATIC / SYMBOLIC / STRUCTURAL LOGIC', 'PHYSICS LOCKS', 'AUDIO LOCKS', 'CONTINUITY LOCKS', 'GENERATION PRIORITY ORDER', 'FINAL STATE'];
  // Q13C as sent (prompts/sent/Q13C_v2.txt), wrapped for the terminal
  const Q13C = ['# AUTEUR VIDEO PROMPT', '## THE WEIGHT OF HEAVEN — Q13C', '   · THE TREATY HOUSE, THE HALL', '   · THE GLOVED HAND', 'References: @Image 1 — first frame:', '  the shard on the last sheet,', '  the lamp beside it',
    'Reference mode · 5 s · 1 shot · 2.35:1', '', '## SCENE INTENT', 'A woman in white gloves picks up a', 'broken piece of grey rock from a sheet', 'of paper on the floor and takes it', 'away with her. One held shot.', '',
    '## GLOBAL LOCKS', 'Character identity — one hand only', 'is seen: a woman\'s left hand in a thin', 'white cloth dress glove ...', '', '## MOVIE COLOR', '## VOICE DNA (immutable)', 'No voice.', '## AUDIO DESIGN',
    'Lamp hiss. Cloth on stone; stone', 'leaving paper. Quiet room.', '## FIRST-FRAME ANCHOR', '## SHOT-BY-SHOT BREAKDOWN', '[TIME] 0.0–5.0 s', '[CAM] close, 50 mm ... holds still',
    '[ACT] ... By 2.4 s she has it ...', '[STATE OUT] The sheet without the', 'rock; the lamp.', '## PERFORMANCE ARC', '## PHYSICS LOCKS', '## AUDIO LOCKS', '## CONTINUITY LOCKS', '## GENERATION PRIORITY ORDER', '## FINAL STATE',
    'The sheet without the rock, the lamp', 'beside it, as in the last second of', 'the shot.'];
  // the thirty prompts sent from Q05 on, each with a picture for a FINAL STATE (prompts/sent/)
  const DRIFT = ['Q05', 'Q06', 'Q07', 'Q07P', 'Q07R', 'Q08A v1', 'Q08A v2', 'Q08B v1', 'Q08B v2', 'Q09 v1', 'Q09 v2', 'Q10 v1', 'Q10 v2', 'Q11H v1', 'Q11H v2', 'Q11',
    'Q12A', 'Q12B', 'Q13A', 'Q13B', 'Q13C', 'Q14A', 'Q14B ff', 'Q14B ref', 'Q14C', 'Q14D', 'Q14E', 'Q15A', 'Q15B', 'Q15C'];
  const SERATH = 'SERATH: The high speech of Orison: a soft, unplaced Received Pronunciation, older and gentler than a modern one, with no regional mark. A woman of fifty-five with a low alto, warm but closed, a little grain at the bottom of the range.';

  // the template as a document (left), the lit section enlarged on its own band; o.out lifts the lit row away (it flies to the stage)
  const TX = 80, TY = 80, TW = 720;
  function template(c, lit, o) { return MKB.template(c.g, TX, TY, TW, SECTIONS, lit, o || {}); }
  // a section's heading flies from its lit row to the stage (x, y), growing to 64 px
  function flyHead(c, r, t0, text, x, y, col) {
    const g = c.g, k = seg(c.t, t0, t0 + 0.5, 'outCubic'); if (k <= 0 || !r) return;
    const px = lerp(46, 64, k), cx = lerp(r.x + 20, x, k), cy = lerp(r.y + r.h / 2, y, k);
    g.save(); g.font = '900 ' + px + 'px ' + MKB.FONT; const w = g.measureText(text).width + 50; g.restore();
    MKB.rr(c.g, cx - 25, cy - px * 0.85, w, px * 1.7, 14); MKB.ink(g, '#FFE3B8', 4.6);
    MKB.text(g, text, cx, cy + 2, { px, weight: 900, align: 'left', color: col || '#C0562A' });
  }
  const R = { x: 860, w: 1000 };   // the stage, right of the template

  FILM.seq({
    id: 'C08', title: 'The auteur prompt', chapter: 'The auteur prompt', from: T.open,
    sound(S) {
      S.cue('unroll', T.open + 0.3, { x: 500 }); S.cue('click', T.intent, { x: 500 }); S.cue('click', T.locks, { x: 500 }); S.cue('click', T.voice, { x: 500 });
      S.cue('stamp', T.pasted + 0.3, { x: 1300 }); S.cue('click', T.shot, { x: 500 }); S.cue('click', T.last, { x: 500 });
      S.cue('typing', T.sent, { x: 500 }); S.cue('ding', T.right + 0.1, { x: 1400 }); S.cue('paper_flurry', T.drift, { x: 960 }); S.cue('thud', T.pastedBack + 0.6, { x: 700 });
      S.cue('typing', T.still, { x: 1200 }); S.cue('check', T.section, { x: 960 });
    },
    shots: [
      { at: T.open, name: 'the template opens: sixteen sections; you look it over', in: { type: 'wipe', dir: 'right' }, push: { from: 1.0, to: 1.04, x: 600, y: 520 },
        draw(c) {
          MKB.bg(c, BG); const g = c.g, t = c.t; const sl = MKB.slide(t, T.open + 0.2, 0.5, 120);
          g.save(); g.globalAlpha *= sl.a; g.translate(0, sl.d); template(c, -1); g.restore();
          MKB.hero(c, { x: 1400, y: 1020, s: 0.64, face: -1, pose: t > T.auteur ? 'point' : 'stand', expr: t > T.auteur ? 'hopeful' : 'neutral', look: [1, -0.2], turn: 0.45 });
          STAGE.chapterCard(c, T.open + 0.05, T.open + 2.0, 'The auteur prompt', { x: 1360, y: 230, scale: 0.6 });
        } },
      { at: T.first, name: 'its first rule, from the template\'s header: never generic prose; the five things every line names', in: 'cut', push: { from: 1.0, to: 1.03, x: 1300, y: 400 },
        draw(c) {
          MKB.bg(c, BG2); const g = c.g, t = c.t; template(c, -1);
          const sl = MKB.slide(t, T.generic - 0.3, 0.45, 90);
          if (sl.on) { g.save(); g.globalAlpha *= sl.a; g.translate(0, sl.d); const x = R.x, y = 110, w = 960, lines = MKB.wrap(g, 'Never generic prompt prose: every line names this film\'s people, places, objects, light and sound.', w - 90, 48, 700);
            MKB.rr(g, x + 12, y + 14, w, 150 + lines.length * 63, 22); g.fillStyle = 'rgba(28,28,28,0.18)'; g.fill(); MKB.rr(g, x, y, w, 150 + lines.length * 63, 22); MKB.ink(g, '#FFFFFF', 4.6);
            MKB.text(g, 'NEVER GENERIC', x + 45, y + 70, { px: 64, weight: 900, align: 'left', color: '#C0562A' });
            lines.forEach((ln, i) => MKB.text(g, ln, x + 45, y + 150 + i * 63, { px: 48, weight: 700, align: 'left', color: '#2D3340' })); g.restore(); }
          ['PEOPLE', 'PLACES', 'OBJECTS', 'LIGHT', 'SOUND'].forEach((w, i) => { const k = MKB.slide(t, T.names + 0.1 + i * 0.25, 0.35, 50); if (!k.on) return;
            g.save(); g.globalAlpha *= k.a; MK.chip(g, w, R.x + 10 + (i % 3) * 250, 600 + Math.floor(i / 3) * 100 + k.d, { px: 48, align: 'left', color: '#3A8594' }); g.restore(); });
          MKB.hero(c, { x: 1730, y: 1010, s: 0.6, face: -1, pose: t > T.names ? 'point' : 'think', expr: t > T.names ? 'hopeful' : 'neutral', look: [1, -0.4], turn: 0.5 });
        } },
      { at: T.intent, name: 'SCENE INTENT lights: what the scene does, beside Q13C\'s first frame', in: 'cut', push: { from: 1.0, to: 1.03, x: 1300, y: 400 },
        draw(c) {
          MKB.bg(c, BG2); const g = c.g, t = c.t; const r = template(c, 2);
          flyHead(c, r, T.intent, 'SCENE INTENT', R.x + 25, 110);
          const sl = MKB.slide(t, T.intent + 0.2, 0.45, 70); MKB.photo(g, 'b_q13c_first', R.x, 200 + sl.d, 960, 418, { a: sl.a, rot: 0.6 });
          const tx = MKB.slide(t, T.intent + 0.5, 0.4, 40);
          if (tx.on) { g.save(); g.globalAlpha *= tx.a; ['A woman in white gloves picks up', 'a broken piece of grey rock …'].forEach((ln, i) => MKB.text(g, ln, R.x, 720 + i * 76 + tx.d, { px: 56, weight: 800, align: 'left', color: '#2D3340' })); g.restore(); }
        } },
      { at: T.locks, name: 'GLOBAL LOCKS lights: who (her sheet), what they wear, where (the hall), what stands there (the shard)', in: 'cut', push: { from: 1.0, to: 1.03, x: 1300, y: 500 },
        draw(c) {
          MKB.bg(c, BG2); const g = c.g, t = c.t; const r = template(c, 3);
          flyHead(c, r, T.locks, 'GLOBAL LOCKS', R.x + 25, 110);
          const sh = { x: R.x, y: 190, w: 960, h: 535 }, sl = MKB.slide(t, T.locks + 0.2, 0.45, 70);
          MKB.photo(g, 'b_sheet1_8', sh.x, sh.y + sl.d, sh.w, sh.h, { a: sl.a });
          const pin = (fx, fy, t0, label, lx, ly) => { const k = seg(t, t0, t0 + 0.3, 'outBack'); if (k <= 0) return; const px = sh.x + fx * sh.w, py = sh.y + fy * sh.h;
            g.save(); g.beginPath(); g.arc(px, py, 18 * k, 0, 7); MKB.ink(g, '#D14A44', 4); g.globalAlpha *= clamp(k, 0, 1); MK.chip(g, label, lx, ly, { px: 48, color: '#3A8594' }); g.restore(); };
          pin(0.8, 0.36, T.who - 0.05, 'CHARACTER IDENTITY', sh.x + 0.6 * sh.w, sh.y + 0.9 * sh.h);
          pin(0.18, 0.42, T.wear - 0.05, 'WARDROBE', sh.x + 0.2 * sh.w, sh.y + 0.08 * sh.h);
          [['b_hall_ref8', 'LOCATION', T.where - 0.1, R.x], ['b_shard_ref8', 'PROPS AND STATE', T.where + 0.4, R.x + 500]].forEach(([n, lb, t0, x]) => {
            const k = MKB.slide(t, t0, 0.4, 60); if (!k.on) return; g.save(); g.globalAlpha *= k.a;
            MKB.photo(g, n, x, 780 + k.d, 420, 150, { rot: -1, border: 8 }); MK.chip(g, lb, x + 210, 930 + k.d, { px: 48, color: '#EC9547' }); g.restore(); });
        } },
      { at: T.voice, name: 'VOICE DNA (immutable) lights: Serath\'s paragraph beside her face; pasted unchanged into five prompts', in: 'cut', push: { from: 1.0, to: 1.04, x: 1300, y: 420 },
        draw(c) {
          MKB.bg(c, BG2); const g = c.g, t = c.t; const r = template(c, 5);
          flyHead(c, r, T.voice, 'VOICE DNA · IMMUTABLE', R.x + 25, 110, '#28606C');
          const sl = MKB.slide(t, T.voice + 0.3, 0.45, 70);
          if (sl.on) { g.save(); g.globalAlpha *= sl.a; g.translate(0, sl.d);
            MKB.photo(g, 'b_serath_face8', R.x, 200, 300, 400, { crop: [0, 0.03, 1, 0.8], rot: -1.5 });
            MKB.rr(g, R.x + 340, 200, 640, 400, 18); MKB.ink(g, '#FFFFFF', 4.6);
            MKB.text(g, 'SERATH:', R.x + 380, 262, { px: 48, weight: 900, align: 'left', color: '#28606C' });
            ['The high speech of Orison:', 'a soft, unplaced Received…'].forEach((ln, i) => MKB.text(g, ln, R.x + 380, 336 + i * 64, { px: 48, weight: 700, align: 'left', color: '#2D3340', maxW: 570 }));
            g.fillStyle = '#C9D1DC'; [520, 470, 540].forEach((bw, i) => { MKB.rr(g, R.x + 380, 456 + i * 40, bw, 18, 8); g.fill(); });
            g.restore(); }
          ['Q10', 'Q11', 'Q12A', 'Q12B', 'Q13B'].forEach((n, i) => {   // five prompts; the paragraph flies into each unchanged
            const k = seg(t, T.pasted - 0.2 + i * 0.18, T.pasted + 0.1 + i * 0.18, 'outCubic'), fly = seg(t, T.pasted + 0.2 + i * 0.28, T.pasted + 0.7 + i * 0.28, 'inOutCubic'); if (k <= 0) return;
            const x = R.x + i * 200, y = 680 + (1 - k) * 60; g.save(); g.globalAlpha *= k; MKB.rr(g, x, y, 180, 240, 12); MKB.ink(g, '#FFFFFF', 4);
            MKB.text(g, n, x + 90, y + 48, { px: 44, weight: 900 }); g.fillStyle = '#C9D1DC'; for (let l = 0; l < 3; l++) g.fillRect(x + 22, y + 176 + l * 18, 136 - (l % 2) * 40, 9); g.restore();
            if (fly > 0) { const fx = lerp(R.x + 380, x + 18, fly), fy = lerp(452, y + 92, fly), fw = lerp(500, 144, fly), fh = lerp(70, 70, fly);
              g.save(); g.globalAlpha *= fly < 1 ? 0.8 : 1; MKB.rr(g, fx, fy, fw, fh, 8); MKB.ink(g, '#9CC9CF', 3); g.restore(); }
          });
        } },
      { at: T.shot, name: 'SHOT-BY-SHOT BREAKDOWN lights: Q13C\'s one shot as a 5 s strip, a tag a lane; [STATE OUT] at its end; then the locks and the priority order', in: 'cut', push: { from: 1.0, to: 1.03, x: 1300, y: 420 },
        draw(c) {
          MKB.bg(c, BG2); const g = c.g, t = c.t;
          const lock = seg(t, T.ends + 1.0, T.ends + 1.8), lit = lock <= 0 ? 8 : [11, 12, 13, 14][Math.min(3, Math.floor(lock * 4))];
          template(c, lit);
          const x0 = R.x + 230, x1 = R.x + 990, ty = 150, ph = seg(t, T.shot + 0.3, T.ends + 0.4, 'linear');   // the ruler, 0 to 5 s, a playhead
          MKB.photo(g, 'b_q13c_first', R.x, ty - 50, 200, 87, { border: 5 }); MKB.text(g, '[TIME] 0.0–5.0 s', R.x + 230, ty + 70, { px: 40, weight: 800, align: 'left', color: '#5B616C' });
          MKB.rr(g, x0, ty - 10, x1 - x0, 20, 10); MKB.ink(g, '#D9DEE5', 3);
          for (let i = 0; i <= 5; i++) { const lx = lerp(x0, x1, i / 5); g.fillStyle = MKB.INK; g.fillRect(lx - 2, ty - 22, 4, 44); }
          const hx = lerp(x0, x1, ph); g.fillStyle = '#EC9547'; g.fillRect(hx - 4, ty - 34, 8, 760); g.beginPath(); g.arc(hx, ty - 34, 14, 0, 7); MKB.ink(g, '#EC9547', 3);
          const LANES = [['[CAM]', 'close, 50 mm … holds still', 0], ['[BLOCK]', 'the hand comes in, top left', 0], ['[ACT]', 'by 2.4 s she has it', 2.4], ['[DIALOGUE]', 'none', 0], ['[SFX]', 'lamp hiss; cloth on stone …', 0], ['[STATE OUT]', 'the sheet without the rock', 5]];
          LANES.forEach(([tag, txt, at], i) => { const k = MKB.slide(t, T.shot + 0.35 + i * 0.3, 0.3, 40); if (!k.on) return; const y = 300 + i * 110, so = i === 5, on = so && t > T.ends + 0.3;
            g.save(); g.globalAlpha *= k.a; g.translate(0, k.d * 0.3);
            MK.chip(g, tag, R.x, y, { px: 40, align: 'left', color: so ? '#EC9547' : '#2D3340' });
            if (at) { const mx = lerp(x0, x1, at / 5); g.beginPath(); g.arc(mx, ty, 16, 0, 7); MKB.ink(g, so ? '#EC9547' : '#3A8594', 3.4); }   // its moment, on the ruler
            MKB.text(g, txt, R.x + 300, y + 2, { px: on ? 48 : 40, weight: on ? 900 : 700, align: 'left', color: on ? '#C0562A' : '#2D3340', maxW: 660 }); g.restore(); });
        } },
      { at: T.last, name: 'FINAL STATE lights: the template asks for a feeling; you put a hand to your chest', in: 'cut', push: { from: 1.0, to: 1.04, x: 1100, y: 500 },
        draw(c) {
          MKB.bg(c, BG2); const g = c.g, t = c.t; const r = template(c, 15);
          flyHead(c, r, T.last, 'FINAL STATE', R.x + 25, 140);
          const sl = MKB.slide(t, T.last + 0.35, 0.45, 70);
          if (sl.on) { g.save(); g.globalAlpha *= sl.a; g.translate(0, sl.d); MKB.rr(g, R.x, 240, 700, 420, 22); MKB.ink(g, '#FFFFFF', 4.6);
            ['The exact emotional', 'feeling the generation', 'must leave behind, in one', 'or two sentences.'].forEach((ln, i) => MKB.text(g, ln, R.x + 40, 320 + i * 78, { px: 52, weight: i < 2 ? 900 : 700, align: 'left', color: i < 2 ? '#C0562A' : '#2D3340', maxW: 630 }));
            g.restore(); }
          const felt = t > W('feeling', { after: T.last }) - 0.1;
          MKB.hero(c, { x: 1700, y: 1020, s: 0.64, face: -1, pose: felt ? 'hand_chest' : 'stand', expr: felt ? 'proud' : 'neutral', look: [1, -0.3], turn: 0.45 });
        } },
      { at: T.sent, name: 'Q13C as sent scrolls in a terminal; its take plays beside it to the last frame (picture only)', in: { type: 'wipe', dir: 'right' },
        clips: [{ name: 'b_q13c_t1', rect: [1000, 240, 860, 375], srcIn: 0.0, audio: false, from: 0.9 }],
        draw(c) {
          MKB.bg(c, '#2E3440'); const g = c.g, t = c.t;
          const sc = Math.floor(clamp((t - T.sent - 0.3) * 4.2, 0, Q13C.length - 16));
          MK.term(g, 60, 100, 880, 880, { title: 'Q13C · as sent', px: 34, lines: Q13C.slice(sc, sc + 15).map(s => ({ text: s, color: s.startsWith('##') || s.startsWith('#') ? '#F2C37A' : '#E8ECF2' })) });
          MKB.monitor(c, c.shot.clips[0], t > T.sent + 0.9 + 5.0 ? 'b_q13c_last' : 'b_q13c_first');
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
          MKB.equals(g, 1040, 420, 80, { a: sl.a });
          MKB.photo(g, 'b_q13c_last', 1130, 260 + sl.d, 720, 314, { rot: 1.5, a: sl.a });
          const a = MKB.slide(t, T.picture + 0.2, 0.35, 40), b = MKB.slide(t, T.feeling, 0.35, 40);
          if (a.on) { g.save(); g.globalAlpha *= a.a; MKB.icon(g, 'check', 1260, 790, 1.0); MKB.text(g, 'a picture', 1310, 792, { px: 56, weight: 900, align: 'left' }); g.restore(); }
          if (b.on) { g.save(); g.globalAlpha *= b.a; MKB.icon(g, 'cross', 1260, 900, 1.0); MKB.text(g, 'a feeling', 1310, 902, { px: 56, weight: 900, align: 'left', color: '#D9443B' }); g.restore(); }
        } },
      { at: T.drift, name: 'thirty prompts from Q05 on, each FINAL STATE a picture: the files fill, each with its red line', in: { type: 'slide', dir: 'up' }, push: { from: 1.0, to: 1.03, x: 960, y: 500 },
        draw(c) {
          MKB.bg(c, BG2); const g = c.g, t = c.t; let n = 0;
          DRIFT.forEach((nm, i) => { const k = seg(t, T.drift + 0.1 + i * 0.065, T.drift + 0.35 + i * 0.065, 'outCubic'); if (k <= 0) return; n++;
            const x = 90 + (i % 6) * 240, y = 100 + Math.floor(i / 6) * 170 + (1 - k) * 30;
            g.save(); g.globalAlpha *= clamp(k * 2, 0, 1); MKB.rr(g, x, y, 210, 140, 12); MKB.ink(g, '#FFFFFF', 3.4);
            MKB.text(g, nm, x + 105, y + 48, { px: 40, weight: 900, maxW: 190 }); g.fillStyle = '#D9443B'; MKB.rr(g, x + 20, y + 92, 170, 22, 8); g.fill(); g.restore(); });
          MKB.text(g, String(n), 1710, 420, { px: 200, weight: 900, color: '#FFFFFF', outline: true });
          MKB.text(g, 'prompts', 1710, 560, { px: 56, weight: 900, color: '#2D3340' });
        } },
      { at: T.pastedBack, name: 'the studio: the template slides back from the author\'s chair onto the desk beside Claude; the author\'s message is typed as the voice asks it; you wince', in: 'cut', push: { from: 1.0, to: 1.04, x: 960, y: 560 },
        draw(c) {
          c.impact(T.pastedBack + 0.6, 0.3, 6); const g = c.g, t = c.t;   // the studio: Claude's terminal on the laptop
          const A = MK.studio(c, { shelf: true, book: true, desk: true, chair: true, laptop: { cx: 470, sw: 700, screen: (q, r) => MK.term(q, r.x, r.y, r.w, r.h, { title: 'Claude Code', px: 40, typed: (t - T.still + 0.05) * 26, cursor: t > T.still - 0.2, lines: [{ who: 'author', text: 'Are you still using\nthis my prompt!?' }] }) } });
          const k = seg(t, T.pastedBack + 0.1, T.pastedBack + 0.6, 'outCubic');   // from the author's chair, onto the desk
          g.save(); g.translate(lerp(1250, 850, k), lerp(560, 440, k) - Math.sin(k * Math.PI) * 140); g.rotate(lerp(0.3, -0.03, k)); g.globalAlpha *= clamp(k * 3, 0, 1);
          MK.doc(g, 0, 0, 300, 330, { title: 'TEMPLATE', rows: SECTIONS.slice(1, 5), rowH: 44 }); g.restore();
          const asked = t > T.still + 0.3;
          MKB.hero(c, { x: A.hero.x, y: A.hero.y, s: A.hero.s, face: -1, pose: asked ? 'hand_mouth' : 'stand', expr: asked ? 'surprised' : 'neutral', look: asked ? [1, -0.3] : [1, 0.1], turn: 0.45 });
        } },
      { at: T.copy, name: 'Copy this: the sixteen sections ticked in both, the template and Q13C as sent; Q13C\'s FINAL STATE fails', in: { type: 'wipe', dir: 'right' },
        draw(c) {
          MKB.bg(c, BG2); const g = c.g, t = c.t;
          const n = Math.floor(clamp((t - T.copy - 0.5) / 2.4, 0, 1) * 16 + 1e-6);
          MKB.rr(g, 70, 50, 1780, 740, 22); MKB.ink(g, '#FFFFFF', 4.6); MKB.rr(g, 70, 50, 1780, 88, 22); MKB.ink(g, '#2D3340', 4.6);
          MKB.text(g, '16 SECTIONS', 110, 96, { px: 48, weight: 900, color: '#FFFFFF', align: 'left' });
          g.beginPath(); g.arc(1030, 94, 18, 0, 7); MKB.ink(g, '#3A8594', 3); MKB.text(g, 'TEMPLATE', 1062, 96, { px: 44, weight: 900, color: '#FFFFFF', align: 'left' });
          g.beginPath(); g.arc(1370, 94, 18, 0, 7); MKB.ink(g, '#F2C37A', 3); MKB.text(g, 'Q13C AS SENT', 1402, 96, { px: 44, weight: 900, color: '#FFFFFF', align: 'left' });
          SECTIONS.forEach((sname, i) => { const col = Math.floor(i / 8), row = i % 8, x = 100 + col * 880, y = 160 + row * 76, done = i < n, bad = i === 15;
            if (done && bad) { MKB.rr(g, x - 10, y - 4, 860, 70, 10); g.fillStyle = '#FBD5D2'; g.fill(); }
            MKB.text(g, sname, x, y + 33, { px: 40, weight: 800, align: 'left', color: bad && done ? '#C0362C' : '#2D3340', maxW: 640 });
            if (done) { MKB.icon(g, 'check', x + 700, y + 32, 0.62, { color: '#3A8594' }); MKB.icon(g, bad ? 'cross' : 'check', x + 790, y + 32, 0.62, { color: bad ? undefined : '#C99A3E' }); } });
          MK.copyCard(c, 'Tick each section in both files, every time.', T.copy, T.next);
        } },
    ],
  });
})();
