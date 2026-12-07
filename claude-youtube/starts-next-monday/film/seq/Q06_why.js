/* Q06 · WHY YOU DO IT ("And here is why you do it" to "fear in a nicer outfit")
   The museum. "The Perfect Monday has no risk": Monday you in a glass case on a plinth, spotless. "Nobody sees it": an empty bench.
   "Nobody judges it": three score cards turned to the wall. "It stays beautiful because it never happens": the case glows; the board drops
   in: NEVER ARRIVES, its time flaps never settling. "But the Ugly Tuesday version?": you, real and scruffy, with a wobbly first page.
   "fail": a FAIL stamp hovers. "awkward": a cringe beat with a cricket. "seen": a spotlight; friend, coworker and Mum lean in. "So your
   brain protects you": the brain as a bodyguard, arms wide. "It keeps the dream safe by never letting it start": he locks the dream
   in the vault. "Perfect Monday is just fear in a nicer outfit": Monday you's tracksuit unzips; inside is Fear, small and nervous, who waves. */
(function () {
  'use strict';
  const { W, Wend } = FILM.from(FILM.W('and here is why'));
  const { seg, ease, lerp, clamp } = FILM;
  const T = {
    why: W('and here is why'), perfect: W('the perfect monday'), risk: W('no risk'), sees: W('nobody sees it'), judges: W('nobody judges it'),
    beautiful: W('it stays beautiful'), because: W('because'), never: W('it never happens'), happens: W('happens'), ugly: W('but the ugly'), version: W('version'),
    fail: W('that one can fail'), failWord: W('fail'), awkward: W('that one can be awkward'), awkwardWord: W('awkward'), seen: W('that one can be seen'), seenWord: W('seen'),
    protects: W('so your brain protects'), keeps: W('it keeps the dream'), dream: W('dream'), neverLet: W('never letting it start'), start: W('start', { after: W('never letting') }),
    fearAt: W('perfect monday is just'), fear: W('fear'), outfit: W('outfit'), next: FILM.W('so here is the fix'),
  };
  // the museum with Monday you in the case (o.glow), the front glass after him
  function gallery(c, o) {
    o = o || {}; const t = c.t; MON.museum(c, { glow: o.glow || 0.25 });
    const a = MON.anchor(c, 'museum', 'case'), cl = (MON.anchorRaw(c, 'museum', 'case') || {}).clip, g = c.g;
    if (o.him !== false) {   // kept inside the glass (the kit's case clip)
      g.save(); if (cl) { g.beginPath(); g.rect(cl.x, cl.y, cl.w, cl.h); g.clip(); }
      MON.monday(c, { x: a.x, y: a.y, s: a.s, face: 1, pose: 'strike', expr: 'heroic', glow: o.glow == null ? 0.6 : o.glow, shadow: false }); g.restore(); }
    if (o.mid) o.mid();
    MON.museumFront(c, {});
  }
  // your flat on a Tuesday evening (the Ugly Tuesday beats; the sofa and the mess behind you, no coffee table in front)
  const flat = (c, cam) => { c.camera(cam); MON.living(c, { tod: 'evening', mess: 1, cal: { ring: 1, circle: 1 }, table: false }); };
  const page = (g, x, y, s, t) => {   // the wobbly first attempt: a lopsided notebook page, crossed-out lines, a coffee ring
    g.save(); g.translate(x, y); g.rotate(-0.07); g.scale(s, s);
    g.beginPath(); g.moveTo(-180, -230); g.lineTo(170, -244); g.quadraticCurveTo(190, 0, 176, 236); g.lineTo(-170, 250); g.quadraticCurveTo(-196, 0, -180, -230); g.closePath(); GFX.inked(g, '#FFFDF5', 6);
    for (let i = 0; i < 6; i++) { g.beginPath(); g.moveTo(-150, -170 + i * 64); g.lineTo(150, -178 + i * 64); g.lineWidth = 3; g.strokeStyle = '#BFD8EE'; g.stroke(); }
    const R = FILM.rng('wobblypage'); g.strokeStyle = '#2D4E9A'; g.lineWidth = 6; g.lineCap = 'round';
    for (let i = 0; i < 4; i++) { g.beginPath(); for (let j = 0; j <= 12; j++) g.lineTo(-140 + j * (18 + 8 * (i % 2)), -186 + i * 64 + Math.sin(j * 1.9 + i) * 6 + (R() - 0.5) * 6); g.stroke(); if (i % 2 === 0) { g.beginPath(); g.moveTo(-150, -190 + i * 64); g.lineTo(-150 + 200 + i * 20, -180 + i * 64); g.lineWidth = 7; g.strokeStyle = '#2D4E9A'; g.stroke(); g.lineWidth = 6; } }
    g.beginPath(); g.ellipse(80, 140, 56, 50, 0, 0, Math.PI * 2); g.lineWidth = 9; g.strokeStyle = 'rgba(120,80,40,0.45)'; g.stroke();
    g.restore();
  };

  FILM.seq({
    id: 'Q06', title: 'Why you do it', chapter: 'Why you do it', from: T.why,
    sound(S) {
      S.bed('room_gallery', T.why, T.ugly, { mood: 'a hushed gallery: soft air, a far footstep' });
      S.bed('music_museum', T.why, T.ugly, { mood: 'a little reverent: a slow harp and soft pad, the perfect untouchable thing' });
      S.cue('spotlight', T.perfect, { x: 960, what: 'the case lights up' }); S.cue('choir_ahh', T.perfect + 0.3, { x: 960 });
      S.cue('footstep_echo', T.sees + 0.3, { x: 1500, what: 'an empty gallery' }); S.cue('card_flip', T.judges + 0.3, { x: 960, what: 'the score cards turn to the wall' });
      S.cue('shimmer', T.beautiful, { x: 960, what: 'the case glows' }); MON.boardCues(S, { t0: T.never - 0.1, tFlip: T.happens, prev: 'expected', state: 'never' });
      S.bed('flaps_spinning', T.happens + 0.6, T.ugly, { x: 1100, what: 'the time flaps keep spinning' });
      S.bed('music_comedy_b', T.ugly, T.protects, { mood: 'back to the scruffy comedy bed, a little wobbly; out for the cricket' });
      S.cue('whoosh', T.ugly, { x: 960 }); S.cue('stamp_hover', T.failWord, { x: 1300, what: 'the FAIL stamp hovers, threatening' });
      S.silence(T.awkward, T.seen); S.cue('cricket', T.awkwardWord, { x: 1500 });
      S.cue('spotlight', T.seen, { x: 900 }); S.cue('ooh_crowd_small', T.seenWord + 0.2, { x: 960, what: 'three people lean in' });
      S.bed('music_bodyguard', T.protects, T.fearAt, { mood: 'mock-serious security: a low pulse, a dry snare' });
      S.cue('earpiece_click', T.protects + 0.2, { x: 960 }); S.cue('whoosh', T.keeps, { x: 700, what: 'the dream floats into the vault' }); S.cue('vault_close', T.start - 0.1, { x: 1150 }); S.cue('zip_lock', T.start + 0.25, { x: 1150, what: 'the vault locks' });
      S.cue('unzip', T.fear - 0.8, { x: 960, what: 'the tracksuit unzips' }); S.cue('tiny_hello', T.outfit, { x: 960, what: 'Fear, small and nervous, waves' });
    },
    shots: [
      { at: T.why, name: '"And here is why you do it": the museum, the case lit in the middle', in: MON.WIPE, push: { from: 1.0, to: 1.06, x: 960, y: 480 },
        draw(c) { const t = c.t; gallery(c, { glow: 0.25 + 0.3 * seg(t, T.perfect - 0.5, T.perfect) }); } },
      { at: T.perfect, name: '"The Perfect Monday has no risk": Monday you in the glass case on a plinth, spotless', in: 'cut', push: { from: 1.0, to: 1.05, x: 960, y: 420 },
        draw(c) { const t = c.t; c.camera({ x: 960, y: 480, zoom: 1.5 }); gallery(c, { glow: 0.7 }); GFX.sparkles(c.g, 960, 380, 200, t, 5, '#FFFFFF'); } },
      { at: T.sees, name: '"Nobody sees it": the empty bench', in: 'cut', push: { from: 1.0, to: 1.05, x: 420, y: 820 },
        draw(c) {
          // the kit's bench is at the front left; the stand-in room's at the right
          const kit = ART.hasSet('museum'); c.camera(kit ? { x: 600, y: 720, zoom: 1.6 } : { x: 1450, y: 640, zoom: 1.8 }); gallery(c, { glow: 0.6 });
        } },
      { at: T.judges, name: '"Nobody judges it": three judges\' score cards turned round to face the wall', in: 'cut',
        draw(c) { const t = c.t; MON.softMuseum(c); MON.card(c, 'scoreCards', { x: 960, y: 560, scale: 1, k: 1, turned: seg(t, T.judges + 0.2, T.judges + 1.0) }); } },
      { at: T.beautiful, name: '"It stays beautiful": the case glows, Monday you shining inside it', in: 'cut', push: { from: 1.0, to: 1.06, x: 960, y: 420 },
        draw(c) { const t = c.t; c.camera({ x: 960, y: 520, zoom: 1.25 }); gallery(c, { glow: 0.6 + 0.4 * seg(t, T.beautiful, T.beautiful + 0.8) }); GFX.sparkles(c.g, 960, 360, 220, t, 6, '#FFFFFF'); } },
      // review 1: the board hid Monday you's face in the case; it drops in as its own shot over the softened gallery
      { at: T.never - 0.1, name: '"because it never happens": the board drops in over the softened gallery: NEVER ARRIVES, the flaps never settling', in: 'cut', push: { from: 1.0, to: 1.05, x: 960, y: 420 },
        draw(c) {
          const t = c.t; MON.softMuseum(c);
          c.screen(); c.g.fillStyle = `rgba(40,30,50,${0.25 * seg(t, T.never - 0.1, T.never + 0.4)})`; c.g.fillRect(0, 0, 1920, 1080); c.reset();
          MON.board(c, { t0: T.never - 0.1, state: 'never', prev: 'expected', tFlip: T.happens, dy: 60 });
        } },
      { at: T.ugly, name: '"But the Ugly Tuesday version?": your flat on a Tuesday evening; you, real and scruffy, holding up a wobbly first page', in: MON.WIPE, push: { from: 1.0, to: 1.04, x: 900, y: 520 },
        draw(c) {
          const t = c.t; flat(c, { x: 960, y: 560, zoom: 1.05 });
          MON.you(c, { x: 560, y: 990, s: 0.98, face: 1, pose: 'explain', expr: 'sheepish', look: [0.6, -0.2], turn: 0.3, tremble: 0.6, tint: ART.tintFor(c, 'living') });
          page(c.g, 1250, 520, 1.0 * ease.outBack(seg(t, T.ugly + 0.2, T.ugly + 0.5), 1.6), t);
        } },
      { at: T.fail, name: '"That one can fail": in the flat, a FAIL stamp hovers over the page', in: 'cut', push: { from: 1.0, to: 1.05, x: 1200, y: 520 },
        draw(c) {
          const t = c.t; flat(c, { x: 1000, y: 560, zoom: 1.12 });
          MON.you(c, { x: 640, y: 990, s: 0.98, face: 1, pose: 'explain', expr: 'worried', look: [0.6, -0.8], turn: 0.3, tremble: 1.2, tint: ART.tintFor(c, 'living') });
          page(c.g, 1270, 590, 0.95, t); MON.hoverStamp(c, 1270, 300, 'FAIL', seg(t, T.fail + 0.1, T.failWord + 0.2));
        } },
      { at: T.awkward, name: '"That one can be awkward": the cringe beat in the flat, a frozen grin, a cricket chirping on the rug', in: 'cut', push: { from: 1.0, to: 1.08, x: 760, y: 420 },
        draw(c) {
          const t = c.t; flat(c, { x: 900, y: 600, zoom: 1.35 });
          MON.you(c, { x: 760, y: 990, s: 0.98, face: 1, pose: 'explain', expr: 'sheepish', look: [0, 0], turn: 0.05, breath: false, tint: ART.tintFor(c, 'living') });
          page(c.g, 1290, 600, 0.9, t); MON.prop(c.g, 'cricket', 1300, 1000, 1.3, { t });
        } },
      { at: T.seen, name: '"That one can be seen": a spotlight on you; your friend, a coworker and Mum lean in from the dark', in: 'cut',
        draw(c) {
          const t = c.t; YC.ground(c, 'sand');
          const who = [['friend', 330, 1, T.seenWord - 0.1], ['coworker', 1520, -1, T.seenWord + 0.1], ['mum', 1700, -1, T.seenWord + 0.3]];
          MON.spot(c, 900, 990, seg(t, T.seen, T.seen + 0.3), { dark: 0.62, w0: 90, w1: 300 });
          for (const [w, x, f, t0] of who) { const k = ease.outCubic(seg(t, t0, t0 + 0.45)); if (k > 0) c.fig(w, { x: x - f * 220 * (1 - k), y: 1000, s: 0.92, face: f, pose: 'lean_in', expr: 'gossip', look: [f * 0.8, 0], tint: '#BDB2A8' }); }
          MON.you(c, { x: 900, y: 990, s: 1, face: 1, pose: 'hands_clasped', expr: 'scared', look: [-0.6, 0], turn: 0, tremble: 1.4 });
        } },
      { at: T.protects, name: '"So your brain protects you": the brain as a bodyguard, sunglasses, earpiece, arms wide in front of the case', in: MON.WIPE,
        draw(c) {
          const t = c.t; c.camera({ x: 960, y: 560, zoom: 1.1 });
          gallery(c, { glow: 0.7 });
          MON.brain(c, { x: 960, y: 1010, s: 1.05, face: 1, outfit: 'bodyguard', pose: t > T.protects + 0.3 ? 'arms_wide' : 'stand', hold: null, expr: 'firm' });
        } },
      { at: T.keeps, name: '"It keeps the dream safe by never letting it start": the dream floats into the vault; the brain shuts it, locked', in: 'cut',
        draw(c) {
          const t = c.t, g = c.g; YC.ground(c, 'sky');
          const shut = seg(t, T.start - 0.3, T.start + 0.25), u = ease.inOutSine(seg(t, T.keeps + 0.2, T.neverLet));
          MON.card(c, 'vault', { x: 1220, y: 520, scale: 1.0, k: 1, t: shut, time: t });
          if (shut < 0.6) { const x = lerp(560, 1220, u), y = lerp(330, 520, u) - Math.sin(u * Math.PI) * 120, r = lerp(170, 90, u);
            MON.dream(c, x, y, r, 1, (q, R) => { YC.ground({ g: q }, 'cream'); q.save(); q.translate(x, y + R * 0.62); q.scale(R / 700, R / 700); q.translate(-x, -(y + R * 0.62)); MON.monday(c, { x, y: y + R * 0.62, s: 1, face: 1, pose: 'strike', expr: 'heroic', glow: 0.8, shadow: false }); q.restore(); }); }
          MON.brain(c, { x: 560, y: 1000, s: 0.95, face: 1, outfit: 'bodyguard', pose: shut > 0.9 ? 'nod' : 'stand', arms: shut > 0.9 ? 'folded' : null, hold: null, expr: 'firm', phase: t * 0.6 });
        } },
      { at: T.fearAt, name: '"Perfect Monday is just fear in a nicer outfit": the tracksuit unzips; inside is Fear, small and nervous, who waves', in: MON.WIPE, push: { from: 1.0, to: 1.06, x: 960, y: 520 },
        draw(c) {
          const t = c.t; YC.ground(c, 'cream'); c.camera({ x: 960, y: 560, zoom: 1.35 });
          MON.monday(c, { x: 960, y: 1060, s: 1.05, face: 1, pose: 'akimbo', expr: t > T.fear ? 'sheepish' : 'heroic', glow: 1 - 0.6 * seg(t, T.fear - 0.6, T.fear + 0.4), unzip: ease.inOutSine(seg(t, T.fear - 0.8, T.fear + 0.5)), look: [0, 0.4] });
        } },
    ],
  });
})();
