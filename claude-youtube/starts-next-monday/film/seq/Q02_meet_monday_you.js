/* Q02 · MEET MONDAY YOU ("Let me introduce you to Monday you" to "Except you")
   The theatre: curtains open, a spotlight, Monday you strikes a pose with a glint. His day, four panels popping in on their words: he
   springs out of bed at 5:00, gulps a tall glass, flips through a book, runs his inbox down to 0. "smiles at strangers": a stranger on the
   street, startled into delight. "Monday you is a legend": on a plinth, a LEGEND plate. "There is only one problem": a record-scratch
   freeze. "Monday you does not exist": a dotted outline, IMAGINARY. "You invented him": you at a whiteboard, finishing the drawing.
   "preparing for his arrival like a president": the arrivals hall, the red carpet unrolls, the wall board reads EXPECTED; the five things
   land on the welcome table on their words. "Everything is ready": a checklist ticks all five. "Except you": a hard cut to you on the
   sofa in pajamas, cereal, one sock. */
(function () {
  'use strict';
  const { W, Wend } = FILM.from(FILM.W('let me introduce'));
  const { seg, ease, lerp, clamp } = FILM;
  const T = {
    introduce: W('let me introduce'), mondayYou: W('monday you'), wakesAt: W('monday you wakes'), five: W('five'), drinks: W('drinks'), reads: W('reads'), pages: W('10 pages'),
    answers: W('answers'), email: W('every email'), smiles: W('smiles'), strangers: W('strangers'), legendAt: W('monday you is a legend'), legend: W('legend'),
    problem: W('there is only one problem'), notExistAt: W('monday you does not'), exist: W('exist'), invented: W('you invented him'), him: W('him', { after: W('invented') }),
    preparing: W('and you are preparing'), arrival: W('arrival'), president: W('like a president'), notebook: W('new notebook'), gym: W('gym clothes'), domains: W('14 domain names'),
    ring: W('a ring light'), calendar: W('a colorcoded calendar'), ready: W('everything is ready'), except: W('except you'), next: FILM.W('monday arrives'),
  };
  const ITEMS = [T.notebook, T.gym, T.domains, T.ring, T.calendar];

  // the montage's four panels: each pops in on its word and keeps moving; content drawn as a scene scaled into the panel
  const PANELS = [[84, 72, 856, 452], [980, 72, 856, 452], [84, 556, 856, 452], [980, 556, 856, 452]];
  function panel(c, i, t0, cam, fn) {
    const t = c.t; if (t < t0) return; const g = c.g, [px, py, pw, ph] = PANELS[i], k = ease.outBack(seg(t, t0, t0 + 0.32), 1.5), a = clamp(seg(t, t0, t0 + 0.1), 0, 1);
    c.reset(); g.save(); g.globalAlpha *= a; g.translate(px + pw / 2, py + ph / 2); g.scale(0.82 + 0.18 * k, 0.82 + 0.18 * k); g.translate(-(px + pw / 2), -(py + ph / 2));
    g.save(); GFX.rr(g, px + 10, py + 14, pw, ph, 26); g.fillStyle = 'rgba(70,32,16,0.25)'; g.fill(); g.restore();
    g.save(); GFX.rr(g, px, py, pw, ph, 26); g.clip(); g.fillStyle = '#F7E7CE'; g.fillRect(px, py, pw, ph);
    const z = (cam.zoom || 1) * pw / 1920; g.translate(px + pw / 2, py + ph / 2); g.scale(z, z); g.translate(-cam.x, -cam.y);
    fn(); g.restore();
    GFX.rr(g, px, py, pw, ph, 26); g.lineWidth = 8; g.strokeStyle = '#1c1c1c'; g.stroke(); g.restore(); c.reset();
  }
  // a big open book whose pages flip (the right page lifts and turns over, again and again)
  function flipBook(g, x, y, s, t, t0) {
    g.save(); g.translate(x, y); g.scale(s, s); g.lineJoin = 'round';
    const page = (sd, col) => { g.beginPath(); g.moveTo(0, 0); g.quadraticCurveTo(sd * 120, -40, sd * 300, -20); g.lineTo(sd * 300, 300); g.quadraticCurveTo(sd * 120, 280, 0, 320); g.closePath(); GFX.inked(g, col, 6); };
    GFX.rr(g, -320, -10, 640, 350, 20); GFX.inked(g, '#3A8594', 6); page(-1, '#FFFDF5'); page(1, '#FFFDF5');
    for (const sd of [-1, 1]) for (let i = 0; i < 5; i++) { g.beginPath(); g.moveTo(sd * 40, 50 + i * 46); g.lineTo(sd * 260, 40 + i * 46); g.lineWidth = 6; g.strokeStyle = '#BFD9E6'; g.stroke(); }
    if (t > t0) { const u = ((t - t0) * 2.6) % 1, sx = Math.cos(u * Math.PI); g.save(); g.scale(sx, 1); page(1, sx > 0 ? '#FFFDF5' : '#F3EBDD'); g.restore(); }
    g.restore();
  }
  function plinth(g, x, y, s) {
    g.save(); g.translate(x, y); g.scale(s, s); g.lineJoin = 'round';
    GFX.rr(g, -250, 0, 500, 40, 10); GFX.inked(g, '#E9E2D4', 6); GFX.rr(g, -210, 40, 420, 300, 8); GFX.inked(g, '#F4EDE2', 6); GFX.rr(g, -260, 330, 520, 50, 10); GFX.inked(g, '#E9E2D4', 6);
    g.fillStyle = 'rgba(0,0,0,0.06)'; g.fillRect(120, 44, 86, 284); g.restore();
  }

  FILM.seq({
    id: 'Q02', title: 'Meet Monday you', chapter: 'Meet Monday you', from: T.introduce,
    sound(S) {
      S.bed('music_comedy_a', T.introduce, T.problem, { mood: 'the comedy bed lifts to a little fanfare for Monday you, then a brisk montage' });
      S.cue('curtain', T.introduce + 0.1, { x: 960, what: 'the theatre curtains swish open' }); S.cue('spotlight', T.mondayYou - 0.25, { x: 960 }); S.cue('fanfare_small', T.mondayYou, { x: 960, what: 'Monday you strikes his pose' }); S.cue('sparkle', T.mondayYou + 0.35, { x: 1010, what: 'the glint on his head' });
      S.cue('pop', T.wakesAt, { x: 480, what: 'panel 1' }); S.cue('alarm_ring', T.five - 0.2, { x: 520, what: 'a short ring at 5:00 (half a second)' }); S.cue('boing', T.five, { x: 520, what: 'he springs out of bed' });
      S.cue('pop', T.drinks, { x: 1400, what: 'panel 2' }); S.cue('gulp', T.drinks + 0.3, { x: 1400 });
      S.cue('pop', T.reads, { x: 480, what: 'panel 3' }); S.cue('page_flips', T.reads + 0.2, { x: 480, what: 'pages riffling' });
      S.cue('pop', T.answers, { x: 1400, what: 'panel 4' }); S.cue('counter_down', T.answers + 0.2, { x: 1400, what: 'the inbox counter runs down' }); S.cue('ding', T.email + 0.6, { x: 1400, what: 'inbox at 0' });
      S.cue('whoosh', T.smiles, { x: 960 }); S.cue('gasp', T.strangers - 0.1, { x: 1300, what: 'the stranger, startled' }); S.cue('aww', T.strangers + 0.5, { x: 1300, what: 'delighted' });
      S.cue('choir_ahh', T.legendAt + 0.2, { x: 960, what: 'a little heavenly ahh on the plinth' }); S.cue('ding', T.legend, { x: 960, what: 'the LEGEND plate' });
      S.cue('record_scratch', T.problem, { x: 960 }); S.silence(T.problem + 0.15, T.notExistAt);
      S.bed('music_comedy_b', T.notExistAt, T.except, { mood: 'back in, a sly tiptoe for the imaginary guy, then pomp for the arrivals hall from "like a president"' });
      S.cue('poof', T.exist - 0.1, { x: 960, what: 'he turns into a dotted outline' }); S.cue('whoosh', T.exist + 0.5, { x: 1350, what: 'the IMAGINARY tag slides in' });
      S.cue('marker_squeak', T.invented, { x: 1150, what: 'the marker finishing the drawing' }); S.cue('sparkle', T.him + 0.2, { x: 1300 });
      S.cue('carpet_unroll', T.arrival - 0.6, { x: 960, what: 'the red carpet unrolls toward us' }); S.cue('board_flap', T.preparing + 0.3, { x: 960, what: 'the wall board clatters in: EXPECTED (it reads EXPECTED from the first second in the hall)' }); S.cue('fanfare_small', T.president + 0.1, { x: 960, what: 'a tiny pompous fanfare' });
      ITEMS.forEach((ti, i) => S.cue('thud_soft', ti + 0.25, { x: 1330 + i * 122, what: 'a thing lands on the welcome table' }));
      for (let i = 0; i < 5; i++) S.cue('tick', T.ready + 0.15 + i * 0.22, { x: 900, what: 'a checklist tick' }); S.cue('ding', T.ready + 1.3, { x: 900 });
      S.silence(T.except - 0.05, T.next); S.cue('crunch', T.except + 0.35, { x: 860, what: 'a spoonful of cereal, in the silence' });
    },
    shots: [
      { at: T.introduce, name: '"Let me introduce you to Monday you": the theatre, the curtains open, a spotlight, Monday you strikes his pose with a glint', in: MON.WIPE, push: { from: 1.0, to: 1.06, x: 960, y: 560 },
        draw(c) {
          const t = c.t, open = ease.inOutSine(seg(t, T.introduce + 0.1, T.mondayYou + 0.2));
          const th = YC.theatre(c, { open });
          const st = c.anchor('theatre', 'stage', [960, 760, 0.56]), sp = seg(t, T.mondayYou - 0.3, T.mondayYou);
          MON.spot(c, st.x, st.y, sp, { dark: 0.35, w0: 110, w1: 300 });
          const posed = t > T.mondayYou;
          MON.monday(c, { x: st.x, y: st.y, s: st.s * 1.25, face: 1, pose: posed ? 'strike' : 'stand', expr: posed ? 'heroic' : 'happy', look: [0, 0], glow: sp, dy: posed ? -14 * (1 - ease.outBack(seg(t, T.mondayYou, T.mondayYou + 0.3), 2)) : 0 });
          c.setFront('theatre', { open });
        } },
      { at: T.wakesAt, name: 'His day, panel by panel: springs out of bed at 5:00; gulps a tall glass; flips a book; runs his inbox down to 0', in: 'cut',
        draw(c) {
          const t = c.t; YC.ground(c, 'cream');
          panel(c, 0, T.wakesAt, { x: 960, y: 545, zoom: 1.0 }, () => {   // the whole room, so the spring keeps his head in the panel
            MUM.bedroom(c, { tod: 'dawn', phone: false, clock: false }); MUM.bedroomFront(c, { tod: 'dawn', duvet: 0.3 });
            const j = seg(t, T.five - 0.25, T.five + 0.55), up = Math.sin(j * Math.PI) * 150;
            MON.monday(c, { x: 1180 + 220 * ease.outCubic(j), y: 990 - up, s: 0.8, face: 1, pose: j > 0 && j < 1 ? 'spring' : 'strike', expr: 'heroic', glow: 0.6, shadow: false });
            MON.prop(c.g, 'alarmClock', 420, 640, 0.75, { t, time: '5:00', ring: t < T.five + 0.6 ? 1 : 0, face: false });
          });
          panel(c, 1, T.drinks, { x: 960, y: 440, zoom: 1.6 }, () => {
            YC.ground(c, 'sky');
            MON.monday(c, { x: 960, y: 1060, s: 1, face: 1, pose: 'drink', sip: ease.inOutSine(seg(t, T.drinks + 0.1, T.drinks + 0.6)) * (1 - ease.inOutSine(seg(t, T.reads - 0.6, T.reads - 0.2))), expr: t > T.drinks + 0.2 && t < T.reads - 0.4 ? 'calm_closed' : 'heroic', glow: 0.6 });
          });
          panel(c, 2, T.reads, { x: 960, y: 560, zoom: 1.2 }, () => {
            YC.ground(c, 'sand'); flipBook(c.g, 1180, 470, 1.15, t, T.reads + 0.15);
            MON.monday(c, { x: 520, y: 1010, s: 0.95, face: 1, pose: 'point', expr: 'heroic', look: [0.7, 0.2], glow: 0.6 });
          });
          panel(c, 3, T.answers, { x: 960, y: 540, zoom: 1.05 }, () => {
            YC.ground(c, 'mint');
            // the kit's inbox card keeps its text 44 px on screen, so in a panel it fills the frame: the card alone, centred
            if (!MON.has('inbox')) MON.monday(c, { x: 400, y: 1010, s: 0.9, face: 1, pose: t > T.email + 0.5 ? 'thumbs_up' : 'stand', expr: 'heroic', glow: 0.6 });
            MON.card(c, 'inbox', { x: MON.has('inbox') ? 960 : 1230, y: 540, scale: 1.0, minText: 44, k: 1, n: Math.round(lerp(99, 0, ease.inOutSine(seg(t, T.answers + 0.2, T.email + 0.5)))), time: t });
          });
        } },
      { at: T.smiles, name: '"smiles at strangers": the street; a stranger, startled, then delighted', in: MON.WIPE,
        draw(c) {
          const t = c.t; c.camera({ x: 960, y: 600, zoom: 1.15 });
          const r = MON.street(c, { gate: false }), L = c.anchor('street', 'left', [560, 990, 1]);
          c.setFront('street', { view: 'houses' });   // the window frames and shutters belong to the houses, behind the pavement
          const wk = FILM.walk(t, T.smiles - 0.2, T.strangers - 0.2, 420, 760, { s: L.s });
          MON.monday(c, { x: wk.x, y: L.y, s: L.s, face: 1, pose: wk.moving ? 'walk' : 'wave', walk: wk.walk, expr: 'heroic', look: [0.6, 0], glow: 0.7, phase: t * 1.4 });
          const ws = FILM.walk(t, T.smiles - 0.2, T.strangers - 0.3, 1500, 1260, { s: L.s }), jolt = Math.sin(seg(t, T.strangers - 0.15, T.strangers + 0.25) * Math.PI) * 30;
          c.fig('stranger', { x: ws.x, y: L.y, s: L.s, face: -1, pose: ws.moving ? 'walk' : (t > T.strangers + 0.5 ? 'hand_chest' : 'stand'), walk: ws.walk, dy: -jolt, expr: t < T.strangers - 0.15 ? 'neutral' : t < T.strangers + 0.5 ? 'surprised' : 'delighted', look: [-0.5, 0] });
          if (t > T.strangers + 0.5) GFX.heart(c.g, ws.x - 40, L.y - 900 * L.s, 0.9 * ease.outBack(seg(t, T.strangers + 0.5, T.strangers + 0.8), 2));
        } },
      { at: T.legendAt, name: '"Monday you is a legend": on a plinth, gleaming; the LEGEND plate', in: 'cut', push: { from: 1.0, to: 1.05, x: 960, y: 500 },
        draw(c) {
          const t = c.t; YC.ground(c, 'sand'); const g = c.g;
          g.save(); g.globalAlpha = 0.25; for (let i = 0; i < 14; i++) { const a = i / 14 * Math.PI * 2 + t * 0.08; g.beginPath(); g.moveTo(960, 420); g.arc(960, 420, 1500, a, a + 0.12); g.closePath(); g.fillStyle = '#FFFFFF'; g.fill(); } g.restore();
          // the kit's plinth stands from the start, its brass plate blank until "legend"; Monday you on its top anchor
          const lg = MON.has('legend') ? MON.card(c, 'legend', { x: 960, y: 750, scale: 0.8, k: 1, text: t < T.legend - 0.05 ? ' ' : 'LEGEND', time: t }) : null;
          if (lg && lg.top) MON.monday(c, { x: lg.top.x, y: lg.top.y, s: lg.top.s, face: 1, pose: 'strike', expr: 'heroic', glow: 1, shadow: false });
          else { plinth(g, 960, 700, 1); MON.monday(c, { x: 960, y: 700, s: 0.72, face: 1, pose: 'strike', expr: 'heroic', glow: 1, shadow: false });
            MON.card(c, 'legend', { x: 960, y: 880, scale: 0.9, k: seg(t, T.legend - 0.2, T.legend + 0.2) }); }
          GFX.sparkles(g, 960, 300, 260, t, 6, '#FFFFFF');
        } },
      { at: T.problem, name: '"There is only one problem": a record-scratch stop, the legend frozen and drained', in: 'cut',
        draw(c) {
          const t = c.t, k = seg(t, T.problem, T.problem + 0.12), g = c.g;
          // the frozen, drained legend keeps creeping in (review 1: this held still for 1.5 s)
          c.screen(); g.save(); const z = 1 + 0.04 * ease.outBack(k, 3) + 0.06 * ease.inOutSine(seg(t, T.problem + 0.12, T.notExistAt)); g.translate(960, 540); g.rotate(-0.015 * k); g.scale(z, z); g.translate(-960, -540);
          MON.freeze(c, 'q02legend', T.problem - 0.06, 1); g.restore();
        } },
      { at: T.notExistAt, name: '"Monday you does not exist": he fades to a dotted outline; an IMAGINARY tag', in: 'cut', push: { from: 1.0, to: 1.05, x: 960, y: 520 },
        draw(c) {
          const t = c.t; YC.ground(c, 'cream');
          MON.monday(c, { x: 900, y: 1000, s: 1.0, face: 1, pose: 'strike', expr: 'heroic', glow: 1 - seg(t, T.exist - 0.2, T.exist + 0.3), dotted: ease.inOutSine(seg(t, T.exist - 0.2, T.exist + 0.6)) });
          MON.tag(c, 1420, 560, 'IMAGINARY', T.exist + 0.5, { size: 64 });
        } },
      { at: T.invented, name: '"You invented him": you at a whiteboard, finishing the drawing of him', in: MON.WIPE,
        draw(c) {
          const t = c.t, g = c.g; YC.ground(c, 'peach');
          // the whiteboard on its stand
          for (const sd of [-1, 1]) { g.beginPath(); g.moveTo(1240 + sd * 330, 820); g.lineTo(1240 + sd * 380, 1000); g.lineWidth = 12; g.strokeStyle = '#1c1c1c'; g.stroke(); g.lineWidth = 6; g.strokeStyle = '#9AA3AA'; g.stroke(); }
          GFX.rr(g, 820, 140, 840, 690, 14); GFX.inked(g, '#FFFFFF', 7); GFX.rr(g, 820, 812, 840, 22, 8); GFX.inked(g, '#C9CED4', 4);
          g.save(); GFX.rr(g, 830, 150, 820, 660, 10); g.clip();
          MON.monday(c, { x: 1240, y: 800, s: 0.74, face: 1, pose: 'strike', expr: 'heroic', glow: 0, dotted: 1, shadow: false });
          const fin = seg(t, T.him - 0.1, T.him + 0.4); if (fin > 0) MON.glint(g, 1300, 228, 0.9 * ease.outBack(fin, 2), t, 1);
          g.restore();
          const reach = Math.sin(Math.min(1, seg(t, T.invented, T.him + 0.4)) * Math.PI * 4) * 0.5;
          MON.you(c, { x: 600, y: 990, s: 1, face: 1, pose: 'whiteboard', hold: 'marker', expr: t > T.him + 0.3 ? 'proud' : 'concentrate', look: [0.8, -0.5], turn: 0.5, t: t + reach });
        } },
      { at: T.preparing, name: '"preparing for his arrival like a president": the arrivals hall, the carpet unrolls, the wall board EXPECTED; the five things land on the table on their words', in: MON.WIPE,
        draw(c) {
          const t = c.t, u = ease.inOutSine(seg(t, T.notebook - 0.7, T.notebook - 0.1));
          c.camera({ x: lerp(960, 1290, u), y: lerp(540, 548, u), zoom: lerp(1.0, 1.58, u) });
          const items = ITEMS.map(ti => seg(t, ti - 0.1, ti + 0.6));
          MON.hall(c, { carpet: seg(t, T.arrival - 0.7, T.president + 1.2), board: { rows: MON.boardRows('expected'), boot: seg(t, T.preparing + 0.3, T.preparing + 1.2) }, items, time: t });
          const R = c.anchor('arrivalsHall', 'right', [1600, 1010, 1.02]);
          const pr = (ti) => t > ti && t < ti + 0.7;
          MON.you(c, { x: 1045, y: 850, s: MON.ahS(850), face: 1, pose: ITEMS.some(pr) ? 'explain' : 'stand', expr: t > T.president ? 'proud' : 'happy', look: [0.7, -0.1], turn: 0.3 });
          MON.hallFront(c, {});
          // the tag in screen space, above the book stack once the camera has settled (in world space the 1.8 zoom pushed it into the top edge)
          if (t > T.domains + 0.4) { c.screen(); MON.tag(c, 1160, 250, 'mondayme.io +13', T.domains + 0.4, { size: 56, from: 120 }); }
        } },
      { at: T.ready, name: '"Everything is ready": a checklist ticks all five', in: MON.WIPE_L,
        draw(c) {
          const t = c.t; YC.ground(c, 'mint');
          MON.card(c, 'checklist', { x: 1180, y: 540, scale: 0.95, k: seg(t, T.ready - 0.1, T.ready + 0.25), ticked: seg(t, T.ready + 0.1, T.ready + 1.2) * 5, time: t });
          MON.you(c, { x: 470, y: 990, s: 0.95, face: 1, pose: t > T.ready + 1.3 ? 'thumbs_up' : 'hold_clipboard', hold: t > T.ready + 1.3 ? null : 'clipboard', expr: 'proud', look: [0.6, -0.1], turn: 0.25 });
        } },
      { at: T.except, name: '"Except you": a hard cut to you on the sofa in pajamas, cereal, one sock', in: 'cut', push: { from: 1.0, to: 1.04, x: 860, y: 520 },
        draw(c) {
          const t = c.t; c.camera({ x: 860, y: 600, zoom: 1.45 });
          MON.sofa(c, { tod: 'evening', mess: 1, cal: { ring: 1, circle: 1 } }, { outfit: 'pajamas', socks: 'one', hold: 'cereal', expr: 'tired', look: [0, 0], turn: 0.05, mouth: t > T.except + 0.3 ? 0.3 * Math.abs(Math.sin(t * 9)) : 0 });
        } },
    ],
  });
})();
