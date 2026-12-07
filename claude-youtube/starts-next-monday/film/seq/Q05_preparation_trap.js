/* Q05 · THE PREPARATION TRAP ("Now the preparation trap" to "Shopping that feels like progress")
   A big cartoon cage trap with a shiny notebook as the bait. "You are not lazy": a LAZY label crossed off. "You are very busy getting
   ready": you juggling a ring light, trainers, a notebook and a laptop. "40 videos on how to wake up at 5": a laptop with a generic video
   grid, the counter running to 40. "and you wake up at 9 every day, informed": the bedroom at 9:00; the board drops in (POSTPONED ×40)
   and lifts; you sit up in a graduation cap. The domain in a cart, crossed; the running shoes still in their box; the app downloading
   while you fret; a long receipt; a progress bar full of shopping bags: STARTED 0%. */
(function () {
  'use strict';
  const { W, Wend } = FILM.from(FILM.W('now the preparation trap'));
  const { seg, ease, lerp, clamp } = FILM;
  const T = {
    trap: W('now the preparation trap'), trapWord: W('trap'), lazyAt: W('you are not lazy'), lazy: W('lazy'), busy: W('you are very busy'), ready: W('getting ready'),
    watch: W('you watch 40'), forty: W('40'), wake5: W('wake up at 5'), wake9: W('and you wake up at 9'), nine: W('9'), everyDay: W('every day'), informed: W('informed'),
    domain: W('buying the domain'), notStarting: W('is not starting'), business: W('business'), shoes: W('buying running shoes'), notRunning: W('is not running', { after: W('buying running shoes') }),
    app: W('downloading the app'), notMed: W('not meditating'), shopping: W('it is shopping'), progress: W('shopping that feels'), progressWord: W('progress'),
    next: FILM.W('and here is why'),
  };
  const JUG = ['ringLight', 'trainers', 'notebook', 'laptop'];
  // review 1: too much plain ground; the trap's people beats play in your flat (the evening living room, its mess; no coffee table
  // in front of a standing figure)
  const flat = (c, cam, o) => { c.camera(cam); return MON.living(c, Object.assign({ tod: 'evening', mess: 1, cal: { ring: 1, circle: 1 }, table: false }, o || {})); };
  const TINT = c => ART.tintFor(c, 'living');
  // a search typed in as it is spoken (a cursor blinks while it is empty or typing)
  const typed = (q, u, t) => q.slice(0, Math.round(q.length * u)) + (u < 1 && Math.floor(t * 2.5) % 2 === 0 ? '|' : '');
  function juggled(g, kind, x, y, s, a, t) {
    g.save(); g.translate(x, y); g.rotate(a);
    if (kind === 'ringLight') MON.prop(g, 'ringLight', 0, 240 * s, 0.42 * s, { on: true });
    else if (kind === 'trainers') MON.prop(g, 'trainers', 0, 20 * s, 0.6 * s, {});
    else if (kind === 'notebook') { if (MON.has('notebookProp')) SETS.notebookProp(g, 0, 70 * s, 0.75 * s, { kind: 'new', time: t }); else MON.prop(g, 'notebook', 0, 0, 0.6 * s, {}); }
    else GFX.laptop(g, 0, 60 * s, 0.6 * s, {});
    g.restore();
  }

  FILM.seq({
    id: 'Q05', title: 'The preparation trap', chapter: 'The preparation trap', from: T.trap,
    sound(S) {
      S.bed('music_comedy_a', T.trap, T.next, { mood: 'the comedy bed, busier: a bouncy, slightly frantic run of plucks for the juggling and shopping' });
      S.cue('trap_creak', T.trapWord, { x: 960, what: 'the cage trap creaks on its stick' }); S.cue('sparkle', T.trapWord + 0.3, { x: 960, what: 'the shiny bait' });
      S.cue('marker_squeak', T.lazy + 0.1, { x: 1300, what: 'LAZY crossed off' });
      S.cue('whoosh', T.busy, { x: 960 }); S.bed('juggle_whooshes', T.busy + 0.2, T.watch, { x: 960, what: 'things whirling round' });
      S.cue('laptop_open', T.watch, { x: 960 }); S.cue('counter_up', T.forty - 0.3, { x: 1400, what: 'the video counter runs to 40' }); S.cue('ding', T.wake5 + 0.4, { x: 1400 });
      S.cue('birdsong', T.wake9, { x: 1500, what: 'late morning outside' }); S.cue('alarm_ring', T.wake9 + 0.1, { x: 420, what: 'a short ring at 9:00' });
      MON.boardCues(S, { t0: T.nine }); S.cue('board_flap', T.everyDay + 0.3, { x: 1400, what: 'POSTPONED ×39 ticks to ×40' });
      S.cue('pop', T.informed, { x: 760, what: 'the graduation cap pops onto your head' });
      S.cue('cart_rattle', T.domain, { x: 960 }); S.cue('buzzer_wrong', T.business, { x: 960, what: 'the cross' });
      S.cue('box_lid', T.shoes + 0.5, { x: 1200 }); S.cue('buzzer_wrong', T.notRunning + 0.4, { x: 1200 });
      S.cue('download_blips', T.app + 0.2, { x: 1250, what: 'the download bar creeping' }); S.cue('ding', T.notMed + 0.6, { x: 1250 });
      S.cue('cash', T.shopping, { x: 1250 }); S.cue('receipt_print', T.shopping + 0.1, { x: 1250, what: 'the receipt unrolling, long' });
      S.cue('rustle_bags', T.progress + 0.2, { x: 960, what: 'shopping bags filling the bar' }); S.cue('sad_trombone_short', T.progressWord + 0.4, { x: 960, what: 'STARTED 0%' });
    },
    shots: [
      { at: T.trap, name: '"Now the preparation trap": a big cage trap propped on a stick, a shiny notebook as the bait', in: MON.WIPE, push: { from: 1.0, to: 1.06, x: 960, y: 600 },
        draw(c) { const t = c.t; YC.ground(c, 'peach'); MON.card(c, 'trap', { x: 960, y: 590, scale: 0.85, k: seg(t, T.trap, T.trap + 0.35), time: t }); } },
      { at: T.lazyAt, name: '"You are not lazy": a LAZY label beside you, crossed off', in: 'cut',
        draw(c) {
          const t = c.t, g = c.g; flat(c, { x: 960, y: 560, zoom: 1.08 });
          MON.you(c, { x: 600, y: 990, s: 0.98, face: 1, pose: t > T.lazy + 0.3 ? 'akimbo' : 'stand', expr: t > T.lazy + 0.3 ? 'proud' : 'neutral', look: [0.6, -0.2], turn: 0.25, tint: TINT(c) });
          if (MON.has('labelTag')) MON.card(c, 'labelTag', { x: 1300, y: 460, scale: 0.9, rot: -0.06, k: seg(t, T.lazyAt, T.lazyAt + 0.35), text: 'LAZY', cross: seg(t, T.lazy + 0.1, T.lazy + 0.45), time: t });
          else { const k = ease.outCubic(seg(t, T.lazyAt, T.lazyAt + 0.35)); g.save(); g.globalAlpha = k; GFX.pill(g, 1300 + 120 * (1 - k), 460, 'LAZY', { size: 110 }); g.restore();
            MON.strike(g, 1100, 1500, 470, seg(t, T.lazy + 0.1, T.lazy + 0.45), 22); }
        } },
      { at: T.busy, name: '"You are very busy getting ready": you juggle a ring light, trainers, a notebook and a laptop', in: 'cut', push: { from: 1.0, to: 1.05, x: 960, y: 480 },
        draw(c) {
          const t = c.t, g = c.g; flat(c, { x: 960, y: 520, zoom: 1.0 });
          const f = MON.you(c, { x: 960, y: 1010, s: 0.92, face: 1, pose: 'juggle', expr: t > T.ready ? 'worried' : 'concentrate', look: [0, -0.9], tremble: t > T.ready ? 1.5 : 0, tint: TINT(c) });
          const hd = f.A ? f.A.head : [960, 330];
          JUG.forEach((kind, i) => { const a = t * 3.2 + i * Math.PI / 2, x = 960 + Math.cos(a) * 330, y = hd[1] - 120 + Math.sin(a) * 170; juggled(g, kind, x, y, 1, a * 0.5 + i, t); });
        } },
      { at: T.watch, name: '"You watch 40 videos on how to wake up at 5": a laptop with a generic video grid, the counter running to 40', in: MON.WIPE,
        draw(c) {
          const t = c.t; YC.ground(c, 'sky');
          MON.card(c, 'videoGrid', { x: 960, y: 570, scale: 0.85, k: seg(t, T.watch, T.watch + 0.3), n: Math.max(1, Math.round(lerp(1, 40, ease.inOutSine(seg(t, T.forty - 0.3, T.wake5 + 0.4))))), query: typed('WAKE UP AT 5', seg(t, T.wake5 - 0.1, T.wake5 + 0.55), t), time: t });
        } },
      { at: T.wake9, name: '"and you wake up at 9 every day, informed": the bedroom at 9:00; the board drops in (POSTPONED ×40) and lifts; you sit up in a graduation cap', in: 'cut',
        draw(c) {
          const t = c.t; c.camera({ x: 760, y: 420, zoom: 1.3 });
          const capped = t > T.informed;
          MON.bed(c, { tod: 'day', phone: false, clock: false }, { sit: t > T.wake9 + 0.4, duvet: 0.85, fig: { expr: capped ? 'smug' : 'tired', look: [0, 0], hat: capped ? 'grad_cap' : undefined, dy: capped ? -16 * (1 - ease.outBack(seg(t, T.informed, T.informed + 0.3), 2)) : 0 } });
          const a = c.anchor('bedroom', 'phone', [349, 628, 1]); MON.prop(c.g, 'alarmClock', a.x + 40, a.y + 6, 0.62, { t, time: '9:00', ring: t < T.wake9 + 0.7 ? 1 : 0, face: false });
          // review 1: POSTPONED x40 read for 4 frames and hid your face. A short board (MONDAY YOU only) hangs high over you; x40 lands on
          // "every day" and holds to the wipe (about 1.8 s)
          MON.board(c, { t0: T.nine, state: 'x40', count: 39 + seg(t, T.everyDay + 0.3, T.everyDay + 0.6), rowsN: 1, y: 26 + 131 });
        } },
      { at: T.domain, name: '"Buying the domain is not starting the business": the domain in a shopping cart; a cross', in: MON.WIPE,
        draw(c) {
          const t = c.t; YC.ground(c, 'mint');
          MON.card(c, 'cart', { x: 960, y: 560, scale: 1.0, k: seg(t, T.domain, T.domain + 0.35), name: 'mondayme.io', time: t });
          c.reset(); const u = seg(t, T.business, T.business + 0.35); if (u > 0) GFX.cross(c.g, 1420, 380, 150, u);
        } },
      { at: T.shoes, name: '"Buying running shoes is not running": the shoebox; the lid lifts, the trainers still inside; a cross', in: MON.WIPE_L,
        draw(c) {
          const t = c.t; flat(c, { x: 960, y: 600, zoom: 1.12 });
          MON.you(c, { x: 560, y: 990, s: 0.98, face: 1, pose: t > T.notRunning ? 'shrug' : 'stand', expr: t > T.notRunning ? 'guilty' : 'happy', look: [0.7, 0.4], turn: 0.2, tint: TINT(c) });
          MON.prop(c.g, 'shoebox', 1180, 1000, 1.45, { open: 0.6 * ease.outBack(seg(t, T.shoes + 0.5, T.shoes + 0.9), 1.5) });
          const u = seg(t, T.notRunning + 0.4, T.notRunning + 0.75); if (u > 0) GFX.cross(c.g, 1480, 620, 130, u);
        } },
      { at: T.app, name: '"Downloading the app is not meditating": the app crawling down on a phone while you fret', in: MON.WIPE,
        draw(c) {
          const t = c.t; YC.ground(c, 'sky');
          MON.card(c, 'appDownload', { x: 640, y: 540, scale: 0.92, k: seg(t, T.app, T.app + 0.3), dl: ease.inOutSine(seg(t, T.app + 0.3, T.notMed + 0.6)), time: t });
          MON.you(c, { x: 1380, y: 990, s: 0.95, face: -1, pose: 'head_scratch', expr: 'frazzled', look: [-0.6, -0.1], turn: 0.25, tremble: 1.6, sweat: 1 });
        } },
      { at: T.shopping, name: '"It is shopping": a long receipt unrolls', in: 'cut',
        draw(c) {
          const t = c.t; flat(c, { x: 960, y: 540, zoom: 1.0 });
          MON.you(c, { x: 520, y: 990, s: 0.95, face: 1, pose: 'hand_mouth', expr: 'guilty', look: [0.7, 0.5], turn: 0.25, tint: TINT(c) });
          MON.card(c, 'receiptLong', { x: 1250, y: 150, scale: 0.6, k: 1, len: ease.outCubic(seg(t, T.shopping, T.progress - 0.2)) });
        } },
      { at: T.progress, name: '"Shopping that feels like progress": a progress bar full of shopping bags; its label reads STARTED 0%', in: MON.WIPE,
        draw(c) {
          const t = c.t; YC.ground(c, 'cream');
          MON.card(c, 'progressBags', { x: 960, y: 480, scale: 1, k: seg(t, T.progress, T.progress + 0.3), fill: seg(t, T.progress + 0.2, T.progressWord + 0.3), label: 'STARTED 0%', time: t });
        } },
    ],
  });
})();
