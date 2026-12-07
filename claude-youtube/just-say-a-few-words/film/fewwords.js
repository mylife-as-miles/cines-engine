/* POV: SOMEONE SAYS JUST SAY A FEW WORDS — this video's staging (global FW) and the stand-ins for the kit pieces the Characters and Sets
   agents are drawing now (design/TEAM.md, the contract). Every stand-in is guarded: when kit/pov.js has the id, pose, outfit or
   POV.PROPS.<prop>, or kit/sets.js has SETS.<name>, the kit's piece draws and the stand-in steps aside, so each lands without a sequence
   edit. strip.js lists the stand-ins still drawing (their labels say "stand-in").

   Figures: FW.fig(c, role, o) draws anyone. Roles: you (ART.YOU, the hero in his hoodie), brain, child, and the wedding cast in their
     wedding clothes: mc (boss), bride (sis), groom (coworker), uncle (dad), waiter (stranger), teacher (the 2009 flashback), friend, aunt,
     cousin, mum, and the background guests g_a..g_e (recoloured faces, for the back of a crowd). FW.dressed(role) says how: the kit's
     per-role id, else outfit 'wedding', else a recoloured stand-in (ART.VARIANTS fw_wed_*). Poses the kit is adding get stand-ins built
     from its own (stand_up {rise}, jelly {wob}, hold_mic, mic_talk, trudge, sit_eat {bite}, raise_glass, three_steps {n}, heart_pound,
     laugh, mouth_along, turn_head, check_watch, yawn), and the held props they need are drawn at the hand until the kit's pose draws them.
     FW.seated(c, role, table, o): a guest behind a round table, clipped at its top (the table is the set's). FW.brain(c, o): the nude
     brain (poses hold_card {card: {label, blank}}, walk_out with his mug). FW.child(c, o): the small guest (expr 'stare', pose 'wave').
   Props: FW.prop(g, name, x, y, s, o): POV.PROPS.<name> or the stand-in: mic, micStand, plateRice {steam 0..1, cold, frost}, fork, tray,
     glassRaise, waterBottle, phoneSplash {k, splash}. FW.riceAt(t): the plate's steam over the video (the rice gag).
   Sets: FW.hall(c, o) = SETS.weddingHall (stand-in ART.PH_SETS.weddingHall: the arch, the head table and the couple's places, the
     three-tier cake {cakeFace, cakeLook}, round tables, the dance floor, the mic stand {mic: false hides it}, the doors; o.aisle 0..1
     stretches the aisle). FW.an(c, name) reads its anchors (FW.HALL the stand-in's). FW.hallScene(c, o) stages the whole room with its
     guests; FW.atTable(c, o) is you at your table; FW.atMic(c, o) you at the mic with the head table behind you. FW.aisleShot(c, k) the
     dolly zoom; FW.desert(c, o) the desert road (SETS.desertRoad); FW.head(c, o) the inside of your head (the brain's room, the eye
     windows on the hall, the EXIT door); FW.crowd(c, o) rows of guests whose heads turn (o.lookAt, o.pose, o.expr, o.mouth);
     FW.school(c, o) the 2009 classroom in sepia; FW.kitchen(c, o) the kitchen with its sink; FW.softHall(c) the hall blurred behind cards.
   The running gag: FW.clock(c, o) is THE CLOCK (SETS.speechClock) in screen space at FW.CLOCK, the same entrance every time (it swings in
     from the top on its cable at o.t0; o.out lifts it away), o.secs, o.paused, o.red, o.done. FW.clockSecs(t, prog) runs the readout.
     FW.clockCues(S, o) places clock_card on the entrance and the clock_tick bed while it runs.
   Cards: FW.card(c, name, o): SETS[name] or the stand-in FW.F[name] (speechClock, mistakeCard, panicLabel, lifeRing, photocopier,
     speechBubbleRow, numberTag, lyricBar, fewWords, endlessScroll, flashbackFrame, exitDoor, tumbleweed, applauseMeter, wordCounter,
     stopwatch, earlyBadge, bulletCollapse, nameTags, bellRing, basketPhone, heartThump); the kit's own stepCard, subscribeButton,
     commentJar, trap, timer, pauseIcon as they are. o.x, o.y, o.scale, o.k (0..1 in, 1..2 out), o.time.
   Staging: FW.spot (a spotlight), FW.freeze, FW.soften, FW.panel (a framed inset), FW.sepia, FW.comment, FW.endScreen.
   Flat fills, thick even ink, the series palette; deterministic (no Math.random, no clock). Text at least 44 px tall (64 px for titles). */
(function (global) {
  'use strict';
  const FILM = global.FILM, ART = global.ART, GFX = global.GFX, STAGE = global.STAGE, YC = global.YC, MUM = global.MUM, TOLD = global.TOLD;
  const W = FILM.WIDTH, H = FILM.HEIGHT, TAU = Math.PI * 2, INK = '#1c1c1c';
  const { rr, inked, text } = GFX; const { clamp, seg, ease, lerp } = FILM;
  const FONT = GFX.FONT;
  const LW = () => (global.POV && global.POV.LW && global.POV.LW.figure) || 5;
  const SK = name => (typeof global.SETS !== 'undefined' && global.SETS && typeof global.SETS[name] === 'function') ? global.SETS[name] : null;
  const POVk = () => (typeof global.POV !== 'undefined' && global.POV && typeof global.POV.figure === 'function') ? global.POV : null;
  const ell = (g, x, y, rx, ry, rot) => { g.beginPath(); g.ellipse(x, y, Math.max(0.1, rx), Math.max(0.1, ry), rot || 0, 0, TAU); };
  const line = (g, x0, y0, x1, y1, w, col) => { g.beginPath(); g.moveTo(x0, y0); g.lineTo(x1, y1); g.lineWidth = w || LW(); g.strokeStyle = col || INK; g.lineCap = 'round'; g.stroke(); };
  const FW = global.FW = { SK };
  const stood = k => { ART.placeholders.fig[k] = 1; };
  const stoodSet = k => { ART.placeholders.set[k] = 1; };
  FW.C = { teal: '#3A8594', tealSh: '#2F7280', tealPale: '#CFE9F1', orange: '#F5A454', red: '#E5534B', redSh: '#C9433C', gold: '#F4BF54', goldSh: '#DCA640',
    cream: '#FFF6E6', paper: '#FFFAF0', paperSh: '#F1E6D2', coral: '#E37F78', coralSh: '#C9665F', navy: '#2F4F5E', grey: '#7B848C', sepia: '#A47A4E', sky: '#BFDCE6' };
  const C = FW.C;
  FW.k = (t, t0, d) => seg(t, t0, t0 + (d || 0.4));
  FW.WIPE = { type: 'wipe', dir: 'right' }; FW.WIPE_L = { type: 'wipe', dir: 'left' };

  // ================================================================ what the kits draw
  const castHas = id => { const P = POVk(); return !!(P && P.CAST && P.CAST[id]); };
  const poseHas = n => { const P = POVk(); return !!(P && P.POSES && P.POSES[n]); };
  const exprHas = n => { const P = POVk(); return !!(P && P.EXPR && P.EXPR[n]); };
  const propHas = n => { const P = POVk(); return !!(P && P.PROPS && typeof P.PROPS[n] === 'function'); };
  const holdHas = n => { const P = POVk(); return !!(P && P.HOLD && P.HOLD[n]); };
  const outfitHas = n => { const P = POVk(); if (!P) return false; if (typeof P.supports === 'function' && P.supports('outfit', n)) return true; return !!(P.OUTFITS && P.OUTFITS[n]); };
  const brainPoseHas = n => { const P = POVk(); const F = P && P.FEATURES; return !!(F && Array.isArray(F.brainPoses) && F.brainPoses.includes(n)); };
  Object.assign(FW, { castHas, poseHas, exprHas, propHas, holdHas, outfitHas });
  // does a kit set draw this option? A one-off probe: the set drawn small with and without it (an unknown option changes nothing)
  const probes = {};
  FW.setOptHas = function (name, opt, val, base) {
    const key = name + '|' + opt + '|' + val; if (key in probes) return probes[key];
    const f = SK(name); if (!f) return (probes[key] = false);
    const draw = o => { const cv = FILM.makeCanvas(240, 135); const g = cv.getContext('2d'); g.scale(0.125, 0.125); try { f(g, Object.assign({ t: 0 }, base || {}, o)); } catch (e) { } return g.getImageData(0, 0, 240, 135).data; };
    const a = draw({ [opt]: val }), b = draw({}); let d = 0;
    for (let i = 0; i < a.length; i += 4) if (Math.abs(a[i] - b[i]) + Math.abs(a[i + 1] - b[i + 1]) + Math.abs(a[i + 2] - b[i + 2]) > 30) d++;
    return (probes[key] = d > 40);
  };

  // ================================================================ the cast in wedding clothes
  // the kit's per-role id first, then its outfit for the face, then the recoloured stand-ins of film/art.js (ART.VARIANTS fw_wed_*)
  const WED_OUTFIT = { boss: ['tux', 'wedding'], sis: ['bride', 'wedding'], coworker: ['groom', 'wedding'], stranger: ['waiter', 'wedding'] };
  FW.dressed = function (role) {
    const base = ART.WED_BASE[role] || role;
    if (role !== base && castHas(role)) return { who: role, o: {} };
    for (const nm of (WED_OUTFIT[base] || ['wedding'])) if (outfitHas(nm)) return { who: base, o: { outfit: nm } };
    const key = 'fw_wed_' + base;
    if (ART.VARIANTS[key] && castHas(base)) { stood('wedding clothes (stand-in recolours)'); return { who: key, o: {} }; }
    return { who: base, o: {} };
  };
  // the child, while the kit has no 'child': the sister's face at kid age in a coral party dress (registered under a stand-in id)
  (function childStandIn() {
    const P = POVk(); if (!P || castHas('child') || P.CAST._fw_child || !P.CAST.sis) return;
    P.CAST._fw_child = Object.assign({}, P.CAST.sis, { top: { k: 'knit', c: '#E37F78', sh: '#C9665F', rib: '#F4BF54', cuffC: '#F4BF54' }, bottom: { k: 'skirt', c: '#E37F78', sh: '#C9665F' }, shoes: { k: 'flat', c: '#F4BF54' } });
  })();

  // ================================================================ poses the kit is adding, built from its own until it has them
  const STAND = (P, o) => P.POSES.stand(o);
  const POSE_SI = {
    // rising out of the chair: the hands push on the table, the body leans forward (the caller lifts the figure with rise)
    stand_up: (P, o) => { const b = 1 - clamp(o.rise == null ? 1 : o.rise, 0, 1); return Object.assign(STAND(P, o), { lean: 0.2 * b, armR: { ik: [120, -40 - 60 * (1 - b)], bend: -1, ul: 0.9, hand: 'flat', flip: -1, hrot: 1.4 }, armL: { ik: [-40, -40 - 60 * (1 - b)], bend: 1, ul: 0.9, hand: 'flat', flip: 1, hrot: -1.4 } }); },
    // jelly legs: the knees knock and buckle, the arms out for balance (wob 0..1)
    jelly: (P, o) => { const t = o.t || 0, w = clamp(o.wob == null ? 1 : o.wob, 0, 1), s1 = Math.sin(t * 21), s2 = Math.sin(t * 17 + 1.3), s3 = Math.sin(t * 7);
      return Object.assign(STAND(P, o), { lean: 0.05 * s3 * w, head: { tilt: 0.07 * s3 * w }, legL: { a: (-0.1 + 0.22 * s1) * w, k: (0.35 + 0.3 * s2) * w }, legR: { a: (0.1 + 0.22 * s2) * w, k: (0.35 + 0.3 * s1) * w },
        armR: { a: 1.3 + 0.18 * s3 * w, e: 0.4, hand: 'open', flip: 1 }, armL: { a: -1.3 + 0.18 * s3 * w, e: -0.4, hand: 'open', flip: -1 } }); },
    // both hands on the mic at the mouth
    hold_mic: (P, o) => Object.assign(STAND(P, o), { armR: { ik: [40, -236], bend: -1, ul: 0.9, fl: 0.9, hand: 'fist', flip: -1, hrot: 1.1 }, armL: { ik: [26, -206], bend: 1, ul: 0.9, fl: 0.9, hand: 'fist', flip: 1, hrot: -1.1 } }),
    // one hand on the mic, the other gesturing
    mic_talk: (P, o) => { const t = o.t || 0; return Object.assign(STAND(P, o), { armR: { ik: [44, -244], bend: -1, ul: 0.9, fl: 0.9, hand: 'fist', flip: -1, hrot: 1.1 }, armL: { a: -1.05 - 0.2 * Math.sin(t * 2.7), e: -1.05 + 0.22 * Math.sin(t * 3.3), hand: 'open', flip: -1 } }); },
    // the long walk: a slow stride, bent forward, the head down (the water bottle drawn in the near hand)
    trudge: (P, o) => Object.assign(P.POSES.walk(Object.assign({}, o, { stride: 0.42 })), { lean: 0.15, head: { sink: 10, nod: 0.25 } }),
    // eating at the table: the fork from the plate (bite 0) to the mouth (bite 1)
    sit_eat: (P, o) => { const b = clamp(o.bite || 0, 0, 1); return Object.assign(STAND(P, o), { armR: { ik: [lerp(150, 46, b), lerp(-70, -266, b)], bend: -1, ul: 0.9, fl: 0.9, hand: 'fist', flip: -1, hrot: lerp(0.6, 1.2, b) }, armL: { ik: [-60, -60], bend: 1, ul: 0.9, hand: 'flat', flip: 1, hrot: -1.3 } }); },
    raise_glass: (P, o) => Object.assign(STAND(P, o), { head: { tilt: -0.05 }, armR: { a: 2.45, e: 0.55, hand: 'fist', flip: 1 } }),
    three_steps: (P, o) => { const n = Math.round(clamp(o.n || 1, 1, 3)); return Object.assign(STAND(P, o), { armR: { a: 2.2, e: 0.9, hand: n === 1 ? 'point' : n === 2 ? 'peace' : 'open', flip: 1 } }); },
    heart_pound: (P, o) => Object.assign(STAND(P, o), { armR: { ik: [-12, -168], bend: -1, ul: 0.9, hand: 'flat', flip: -1, hrot: 0.5 } }),
    laugh: (P, o) => { const t = o.t || 0; return Object.assign(STAND(P, o), { head: { tilt: -0.1 + 0.05 * Math.sin(t * 17) }, armR: { ik: [-6, -108], bend: -1, ul: 0.9, hand: 'flat', flip: -1, hrot: 0.4 } }); },
    mouth_along: (P, o) => STAND(P, o),
    turn_head: (P, o) => STAND(P, o),
    check_watch: (P, o) => Object.assign(STAND(P, o), { head: { tilt: 0.08 }, armL: { ik: [74, -150], bend: 1, ul: 0.9, fl: 0.9, hand: 'fist', flip: 1, hrot: -1.3 }, armR: { ik: [64, -176 + 8 * Math.sin((o.t || 0) * 13)], bend: -1, ul: 0.9, hand: 'point', flip: -1, hrot: 1.0 } }),
    yawn: (P, o) => (P.POSES.hand_mouth ? P.POSES.hand_mouth(o) : STAND(P, o)),
    cheer: (P, o) => Object.assign(STAND(P, o), { armR: { a: 2.6 + 0.14 * Math.sin((o.t || 0) * 9), e: 0.9, hand: 'fist', flip: 1 }, armL: { a: -2.6 - 0.14 * Math.sin((o.t || 0) * 9 + 1), e: -0.9, hand: 'fist', flip: -1 } }),
    // a tray held up on the near hand, above the shoulder (the waiter)
    tray_up: (P, o) => Object.assign(STAND(P, o), { armR: { a: 2.25, e: 1.75, hand: 'open', flip: 1, hrot: -0.4 } }),
  };
  const PROP_OF = { hold_mic: 'mic', mic_talk: 'mic', trudge: 'waterBottle', sit_eat: 'fork', raise_glass: 'glassRaise', tray_up: 'tray' };
  const EXPR_SUB = { stare: 'surprised', aghast: 'scared', blank: 'deadpan', bored: 'flat', laugh: 'delighted', unimpressed: 'flat', nervous: 'worried', relieved: 'happy', proud_soft: 'proud', panic: 'scared', content: 'calm_closed' };
  // a standing pose's arms, head and lean on the kit's seated body ('sit', view front or side): guests clap, laugh and cheer in their seats
  function seatedPose(P, name, o, view) {
    const base = P.POSES.sit(Object.assign({}, o, { view }));
    const src = P.POSES[name] ? P.POSES[name](o) : POSE_SI[name] ? POSE_SI[name](P, o) : null;
    if (!src) return base;
    for (const k of ['armL', 'armR', 'head', 'prop', 'prop2', 'expr']) if (src[k] !== undefined) base[k] = src[k];
    if (src.lean) base.lean = (base.lean || 0) + src.lean * 0.6;
    return base;
  }
  const QUIET = { cheer: 1, tray_up: 1, laugh: 0 };
  // o.seated: 'front' | 'side' sits the figure (with seatAt) and keeps a standing pose's arms and head
  function figOpts(who, o) {
    o = Object.assign({}, o || {}); const P = POVk(); const seat = o.seated; delete o.seated; if (!P) return o;
    if (o.expr && EXPR_SUB[o.expr] && !exprHas(o.expr)) { if (o.expr === 'stare') o.noBlink = true; o.expr = EXPR_SUB[o.expr]; }
    if (o.pose === 'walk_back') o.pose = 'walk';
    const name = typeof o.pose === 'string' ? o.pose : null, extra = { bite: o.bite, wob: o.wob, rise: o.rise, n: o.n };
    const mark = () => { if (name && !P.POSES[name] && POSE_SI[name]) { if (!QUIET[name]) stood('pose ' + name + ' (stand-in)'); o._prop = PROP_OF[name]; o._heart = name === 'heart_pound'; o._watch = name === 'check_watch'; if (name === 'yawn' && o.mouth == null) o.mouth = 0.85; } };
    if (seat) {
      if (o.view !== 'back') o.view = seat;
      if (!name || name === 'sit') o.pose = 'sit';
      else if (!(name === 'sit_eat' && P.POSES.sit_eat)) { mark(); o.pose = oo => seatedPose(P, name, Object.assign({}, extra, oo), seat); }
    } else if (name && !P.POSES[name] && POSE_SI[name]) { mark(); const f = POSE_SI[name]; o.pose = oo => f(P, Object.assign({}, extra, oo)); }
    return o;
  }
  // draw the figure, then what its stand-in pose cannot draw yet: the held prop, the heart, the watch
  function figDraw(c, who, o) {
    const pr = o._prop, heart = o._heart, watch = o._watch; delete o._prop; delete o._heart; delete o._watch; delete o._yawn;
    const s = o.s || 1, face = o.face === -1 ? -1 : 1, g = c.g, t = c.t;
    const f = c.fig(who, o);
    if (!f.A) return f;
    const hR = f.A.handR, hL = f.A.handL;
    if (pr === 'mic') FW.prop(g, 'mic', hR[0], hR[1], 0.85 * s, { a: -0.35 * face });
    else if (pr === 'waterBottle') FW.prop(g, 'waterBottle', hR[0], hR[1], 0.8 * s, { a: 0.15 * face });
    else if (pr === 'fork') FW.prop(g, 'fork', hR[0], hR[1], 0.8 * s, { a: -0.5 * face });
    else if (pr === 'glassRaise') FW.prop(g, 'glassRaise', hR[0], hR[1], 0.85 * s, { a: 0.1 * face, t });
    else if (pr === 'tray') FW.prop(g, 'tray', hR[0], hR[1] - 18 * s, 0.85 * s, {});
    if (heart) { const chest = [lerp(f.A.head[0], f.A.pelvis[0], 0.62) + face * 8 * s, lerp(f.A.head[1], f.A.pelvis[1], 0.62)], beat = FW.beat(t, o.bpm || 150);
      GFX.heart(g, chest[0], chest[1], 0.9 * s * (1 + 0.28 * beat), '#E5534B'); }
    if (watch) { ell(g, hL[0] - face * 14 * s, hL[1] - 16 * s, 15 * s, 15 * s); inked(g, '#FFFDF5', 3.5 * s); line(g, hL[0] - face * 14 * s, hL[1] - 16 * s, hL[0] - face * 14 * s, hL[1] - 26 * s, 2.5 * s); }
    return f;
  }
  // a heartbeat: 0..1 spikes at bpm (lub-dub)
  FW.beat = (t, bpm) => { const ph = (t * (bpm || 120) / 60) % 1; return Math.max(Math.exp(-ph * 14), 0.6 * Math.exp(-Math.abs(ph - 0.22) * 18)); };
  // the bride's veil and tiara while the kit's bride is a recolour (drawn after the figure, beside the face, never over it)
  function veil(g, f, s, face) {
    const [hx, hy] = f.A.head, r = f.A.headR; g.save(); g.globalAlpha *= 0.78;
    for (const sd of [-1, 1]) { g.beginPath(); g.moveTo(hx + sd * r * 0.82, hy - r * 0.7); g.quadraticCurveTo(hx + sd * r * 1.25, hy + r * 0.6, hx + sd * r * 1.05, hy + r * 1.9); g.lineTo(hx + sd * r * 0.72, hy + r * 1.75); g.quadraticCurveTo(hx + sd * r * 0.98, hy + r * 0.4, hx + sd * r * 0.7, hy - r * 0.55); g.closePath(); inked(g, '#FFFFFF', 3 * s); }
    g.restore();
    g.beginPath(); g.arc(hx, hy, r * 1.0, -Math.PI * 0.78, -Math.PI * 0.22); g.lineWidth = 10 * s; g.strokeStyle = INK; g.stroke(); g.lineWidth = 5 * s; g.strokeStyle = '#F4E3C3'; g.stroke();
    for (let i = -1; i <= 1; i++) { const a = -Math.PI / 2 + i * 0.32; ell(g, hx + Math.cos(a) * r * 1.02, hy + Math.sin(a) * r * 1.02, 6 * s, 6 * s); inked(g, '#FFFFFF', 2.5 * s); }
  }

  // ================================================================ figures
  FW.fig = function (c, role, o) {
    o = Object.assign({}, o || {});
    if (role === 'you') return figDraw(c, 'you', figOpts('you', o));
    if (role === 'brain') return FW.brain(c, o);
    if (role === 'child') return FW.child(c, o);
    let who = role, extra = {};
    if (o.dress !== false && role !== 'teacher') { const d = FW.dressed(role); who = d.who; extra = d.o; }
    else if (role === 'teacher') who = castHas('teacher') ? 'teacher' : 'mum';
    delete o.dress;
    // the waiter's tray: the kit's holding when it has it, else his near hand up by the shoulder and the stand-in tray on it
    const tray = o.tray && !holdHas('tray'); if (o.tray && !tray) o.hold = 'tray'; delete o.tray;
    if (tray) o.override = Object.assign({}, o.override || {}, { armR: { a: 2.3, e: 1.8, hand: 'open', flip: 1, ik: null } });
    const fo = figOpts(who, Object.assign(extra, o));
    const f = figDraw(c, who, fo);
    if (tray && f.A) FW.prop(c.g, 'tray', f.A.handR[0], f.A.handR[1] - 10 * (o.s || 1), 0.8 * (o.s || 1), {});
    if (role === 'bride' && who === 'fw_wed_sis' && f.A) veil(c.g, f, o.s || 1, o.face || 1);
    if (role === 'teacher' && who === 'mum') stood('teacher (stand-in: mum with chalk)');
    return f;
  };
  FW.you = (c, o) => FW.fig(c, 'you', o);
  FW.child = function (c, o) {
    o = Object.assign({ hold: 'spoon' }, o || {}); const kit = castHas('child');
    if (o.pose === 'wave') o.hold = null;
    if (!kit) { stood('child (stand-in: a small sis in a party dress)'); o.age = 'kid'; }
    if (o.expr === 'stare') { o.noBlink = true; if (!exprHas('stare')) o.expr = 'surprised'; }
    if (!o.hold) delete o.hold;
    return figDraw(c, kit ? 'child' : '_fw_child', figOpts('child', o));
  };

  // ================================================================ the brain (the kit's nude brain), with stand-ins for hold_card and walk_out
  // o.card {label ('OPENING'), blank 0..1 (the card's blank back), k 0..1 (raised)}: the card held up beside his head
  FW.brain = function (c, o) {
    o = Object.assign({ face: 1, s: 1 }, o || {}); const g = c.g, t = c.t, s = o.s;
    if (!castHas('brain')) { stood('brain (missing from the kit)'); return { A: null }; }
    const pose = o.pose || 'stand', card = o.card;
    const fo = Object.assign({}, o); delete fo.card; delete fo.walk; if (fo.tone == null) fo.tone = 'nude';
    if (pose === 'hold_card' && !brainPoseHas('hold_card')) {
      stood('brain pose hold_card (stand-in)'); fo.pose = 'wave'; fo.phase = 0.25; fo.hold = null;
      const f = c.fig('brain', fo);
      if (f.A && card) FW.heldCard(g, f.A.handR[0] + (o.face || 1) * 30 * s, f.A.handR[1] - 120 * s, 0.62 * s, card, t);
      return f;
    }
    if (pose === 'hold_card') { fo.card = card && card.label; fo.blank = card && card.blank; }
    if (pose === 'walk_out' && !brainPoseHas('walk_out')) {
      stood('brain pose walk_out (stand-in)'); fo.pose = 'stand'; if (fo.hold === undefined) fo.hold = 'mug';
      const ph = (o.walk != null ? o.walk : t * 2.2) * Math.PI; const bob = Math.abs(Math.sin(ph)) * 16 * s, tilt = Math.sin(ph) * 0.06;
      g.save(); g.translate(o.x, o.y); g.rotate(tilt); g.translate(-o.x, -o.y); fo.dy = (fo.dy || 0) - bob; const f = c.fig('brain', fo); g.restore(); return f;
    }
    if (fo.hold === undefined && !fo.pose) fo.hold = 'mug';
    return c.fig('brain', fo);
  };
  // the brain's card: a white index card on a stick-less grip, OPENING at the top, a few chalky lines; blank 0..1 flips to its blank back
  FW.heldCard = function (g, x, y, s, card, t) {
    const bl = clamp(card.blank || 0, 0, 1), sx = Math.abs(Math.cos(bl * Math.PI)), back = bl > 0.5, w = 420, h = 280, k = card.k == null ? 1 : card.k;
    if (k <= 0) return; g.save(); g.translate(x, y); g.scale(s * Math.max(0.05, sx) * k, s * k); g.rotate(0.06 * Math.sin((t || 0) * 1.7));
    rr(g, -w / 2 + 8, -h / 2 + 12, w, h, 18); g.fillStyle = 'rgba(60,30,20,0.25)'; g.fill();
    rr(g, -w / 2, -h / 2, w, h, 18); inked(g, back ? '#F7F1E4' : '#FFFFFF', 6);
    if (!back) { text(g, card.label || 'OPENING', 0, -h / 2 + 62, { size: 66, weight: 900, color: C.teal, letter: 3 }); line(g, -w / 2 + 34, -h / 2 + 108, w / 2 - 34, -h / 2 + 108, 4, '#E5534B');
      for (let i = 0; i < 3; i++) { rr(g, -w / 2 + 40, -h / 2 + 140 + i * 40, (w - 80) * (i === 2 ? 0.55 : 1), 14, 7); g.fillStyle = '#C9D3DA'; g.fill(); } }
    g.restore();
  };

  // ================================================================ props: the kit's POV.PROPS, else the stand-ins
  FW.prop = function (g, name, x, y, s, o) {
    o = Object.assign({}, o || {}); s = s || 1; const P = POVk();
    if (P && P.PROPS && typeof P.PROPS[name] === 'function') { try { g.save(); const r = P.PROPS[name](g, x, y, Object.assign({ s, scale: s }, o)); g.restore(); return r; } catch (e) { g.restore(); FILM.warn('POV.PROPS.' + name + ': ' + e.message); } }
    if (!PROP[name]) return null; stood('prop ' + name + ' (stand-in)');
    g.save(); g.translate(x, y); g.scale(s, s); if (o.a) g.rotate(o.a); g.lineJoin = 'round'; g.lineCap = 'round'; const r = PROP[name](g, o); g.restore(); return r;
  };
  const PROP = FW.PROP = {};
  // a hand mic: (0, 0) the grip, the mesh head up
  PROP.mic = function (g) { rr(g, -14, -40, 28, 96, 12); inked(g, '#2E3038', 5); rr(g, -18, -54, 36, 22, 6); inked(g, '#9AA3AA', 4); ell(g, 0, -86, 34, 36); inked(g, '#C9CED4', 5);
    g.save(); ell(g, 0, -86, 34, 36); g.clip(); g.strokeStyle = 'rgba(28,28,28,0.35)'; g.lineWidth = 2.5; for (let i = -3; i <= 3; i++) { g.beginPath(); g.moveTo(i * 10, -130); g.lineTo(i * 10, -40); g.stroke(); g.beginPath(); g.moveTo(-40, -86 + i * 10); g.lineTo(40, -86 + i * 10); g.stroke(); } g.restore();
    ell(g, -10, -98, 8, 6); g.fillStyle = 'rgba(255,255,255,0.7)'; g.fill(); };
  // a mic stand: (0, 0) the foot; o.mic false: no mic on top (you are holding it); the mic at about (0, -560)
  PROP.micStand = function (g, o) {
    ell(g, 0, 0, 74, 16); inked(g, '#3D3F48', 5); line(g, 0, -4, 0, -470, 14); line(g, 0, -4, 0, -470, 7, '#9AA3AA'); rr(g, -12, -300, 24, 34, 6); inked(g, '#3D3F48', 4);
    line(g, 0, -468, 34, -520, 12); line(g, 0, -468, 34, -520, 6, '#9AA3AA');
    if (o.mic !== false) { g.save(); g.translate(40, -530); g.rotate(-0.55); PROP.mic(g); g.restore(); } else { rr(g, 24, -540, 30, 28, 8); inked(g, '#3D3F48', 4); }
  };
  // a plate of plain rice: (0, 0) the plate's centre; o.steam 0..1 (three wisps thinning to one), o.cold (a cooler white, no steam), o.frost 0..1 (a frost sparkle)
  PROP.plateRice = function (g, o) {
    const t = o.t || 0, st = clamp(o.steam == null ? 1 : o.steam, 0, 1), cold = !!o.cold, fr = clamp(o.frost || 0, 0, 1);
    ell(g, 4, 10, 150, 44); g.fillStyle = 'rgba(80,40,20,0.18)'; g.fill();
    ell(g, 0, 0, 150, 44); inked(g, '#FFFFFF', 5); ell(g, 0, -2, 112, 30); inked(g, '#F1ECE3', 3);
    g.beginPath(); g.moveTo(-96, -6); g.bezierCurveTo(-90, -70, 90, -70, 96, -6); g.quadraticCurveTo(0, 14, -96, -6); g.closePath(); inked(g, cold ? '#EEF3F5' : '#FFFDF5', 4.5);
    g.fillStyle = cold ? 'rgba(160,190,205,0.5)' : 'rgba(220,200,160,0.55)'; const R = FILM.rng('rice'); for (let i = 0; i < 26; i++) { const x = -78 + R() * 156, y = -50 + R() * 44 + Math.abs(x) * 0.18; if (y > -4) continue; ell(g, x, y, 5, 3, R() * 3); g.fill(); }
    if (!cold && st > 0) { g.save(); for (let i = 0; i < 3; i++) { const vis = clamp(st * 3 - i, 0, 1) * (i === 0 ? 1 : 1); if (vis <= 0) continue; const u = (t * 0.45 + i * 0.33) % 1, x0 = -40 + i * 40, sway = Math.sin(t * 2 + i) * 10;
      g.globalAlpha = vis * Math.sin(u * Math.PI) * 0.9; g.beginPath(); g.moveTo(x0, -60 - u * 60); g.bezierCurveTo(x0 - 24 + sway, -100 - u * 60, x0 + 24 + sway, -130 - u * 60, x0 + sway, -170 - u * 60); g.lineWidth = 13 - i * 2; g.strokeStyle = '#FFFFFF'; g.stroke(); g.lineWidth = 4; g.strokeStyle = 'rgba(28,28,28,0.18)'; g.stroke(); } g.restore(); }
    if (fr > 0) { g.save(); g.globalAlpha *= fr; GFX.sparkles(g, 0, -40, 90, t, 5, '#BFE6EF'); g.restore(); }
  };
  PROP.fork = function (g) { rr(g, -6, -10, 12, 80, 6); inked(g, '#C9CED4', 3.5); rr(g, -16, -40, 32, 34, 6); inked(g, '#C9CED4', 3.5); for (let i = 0; i < 4; i++) { rr(g, -15 + i * 9, -80, 6, 44, 3); inked(g, '#C9CED4', 2.5); }
    ell(g, 0, -92, 14, 10); g.fillStyle = '#FFFDF5'; g.fill(); g.lineWidth = 2; g.strokeStyle = INK; g.stroke(); };
  // a round tray with three glasses: (0, 0) the tray's centre
  PROP.tray = function (g) { for (let i = 0; i < 3; i++) { const x = -60 + i * 60; g.beginPath(); g.moveTo(x - 18, -90); g.lineTo(x + 18, -90); g.lineTo(x + 12, -40); g.lineTo(x - 12, -40); g.closePath(); inked(g, 'rgba(236,246,248,0.95)', 3.5); rr(g, x - 13, -70, 26, 26, 3); g.fillStyle = '#F4BF54'; g.fill(); line(g, x, -40, x, -14, 3.5); line(g, x - 10, -12, x + 10, -12, 3.5); }
    ell(g, 0, 0, 120, 22); inked(g, '#C9CED4', 5); ell(g, 0, -4, 100, 14); g.lineWidth = 2.5; g.strokeStyle = 'rgba(28,28,28,0.35)'; g.stroke(); };
  // a stemmed glass of something golden and sparkling: (0, 0) the stem grip
  PROP.glassRaise = function (g, o) { const t = o.t || 0; g.beginPath(); g.moveTo(-34, -120); g.lineTo(34, -120); g.quadraticCurveTo(36, -36, 0, -30); g.quadraticCurveTo(-36, -36, -34, -120); g.closePath(); inked(g, 'rgba(236,246,248,0.95)', 4.5);
    g.save(); g.beginPath(); g.moveTo(-30, -96); g.lineTo(30, -96); g.quadraticCurveTo(32, -38, 0, -34); g.quadraticCurveTo(-32, -38, -30, -96); g.closePath(); g.fillStyle = '#F4BF54'; g.fill(); g.restore();
    for (let i = 0; i < 4; i++) { const u = (t * 0.8 + i * 0.27) % 1; ell(g, -14 + i * 9, -40 - u * 50, 3.5, 3.5); g.fillStyle = '#FFFFFF'; g.fill(); }
    line(g, 0, -30, 0, 30, 5); ell(g, 0, 32, 24, 6); inked(g, 'rgba(236,246,248,0.95)', 3.5); };
  PROP.waterBottle = function (g) { rr(g, -26, -110, 52, 150, 16); inked(g, '#CFE9F1', 5); rr(g, -26, -60, 52, 50, 4); inked(g, C.teal, 3.5); rr(g, -14, -134, 28, 26, 6); inked(g, '#3D3F48', 4);
    g.save(); rr(g, -26, -110, 52, 150, 16); g.clip(); g.fillStyle = 'rgba(122,190,220,0.45)'; g.fillRect(-26, -20, 52, 60); g.restore(); };
  // a phone dropping into a basin of water: (0, 0) the water's surface; o.k 0..1 the fall, o.splash 0..1
  PROP.phoneSplash = function (g, o) {
    const k = clamp(o.k || 0, 0, 1), sp = clamp(o.splash || 0, 0, 1);
    if (k < 1) { g.save(); g.translate(0, -340 * (1 - ease.inQuad(k))); g.rotate(-0.8 + 1.6 * k); rr(g, -40, -76, 80, 152, 14); inked(g, '#3D3F48', 5); rr(g, -32, -64, 64, 120, 8); inked(g, '#7BAFE1', 3); g.restore(); }
    if (sp > 0) { const e = ease.outCubic(sp); for (let i = 0; i < 9; i++) { const a = -Math.PI / 2 + (i - 4) * 0.28, d = 60 + 160 * e; ell(g, Math.cos(a) * d * 1.2, -Math.abs(Math.sin(a)) * d + 30 * e * e, 12 * (1 - sp * 0.6), 16 * (1 - sp * 0.6)); inked(g, '#9ED3EA', 3); }
      ell(g, 0, 0, 90 + 90 * e, 18 + 10 * e); g.lineWidth = 5; g.strokeStyle = 'rgba(255,255,255,' + (1 - sp).toFixed(3) + ')'; g.stroke(); }
  };

  // ================================================================ the rice gag: the plate's steam over the video
  // full steam at the start, a slow fade, then "the rice is getting cold": one wisp by "watching"; cold (no steam) back at the wedding
  FW.riceAt = function (t) {
    if (!FW._rice) { const c0 = FILM.W('getting cold'), c1 = FILM.W('watching the rice'), back = FILM.W('back to the wedding'); FW._rice = { c0, c1, back }; }
    const R = FW._rice;
    if (t >= R.back) return { steam: 0, cold: true };
    if (t < R.c0) return { steam: lerp(1, 0.82, clamp(t / R.c0, 0, 1)), cold: false };
    return { steam: lerp(0.82, 0.12, seg(t, R.c0, R.c1 + 0.4, 'inOutSine')), cold: false };
  };
  FW.plate = function (c, x, y, s, o) { return FW.prop(c.g, 'plateRice', x, y, s, Object.assign({ t: c.t }, FW.riceAt(c.t), o || {})); };

  // ================================================================ the reception hall: the stand-in for SETS.weddingHall while the kit lacks it
  const A = (x, y, s, ex) => Object.assign({ x, y, s: s || 1 }, ex || {});
  FW.HALL = {
    floor: A(960, 700), headTable: A(960, 560, 0.47, { w: 540 }), bride: A(888, 744, 0.46), groom: A(1032, 750, 0.48), cake: A(1380, 640, 0.75), doors: A(230, 700, 0.5),
    mic: A(700, 852, 0.66), dance: A(960, 790), yourTable: A(400, 942, 0.92, { rx: 262, ry: 54 }), childTable: A(1520, 942, 0.92, { rx: 262, ry: 54 }),
    backTableL: A(300, 772, 0.5, { rx: 160, ry: 30 }), backTableR: A(1640, 772, 0.5, { rx: 160, ry: 30 }), yourSeat: A(400, 942, 0.92), childSeat: A(1520, 942, 0.92),
    aisleNear: A(560, 1010, 0.95), aisleFar: A(700, 860, 0.66), left: A(420, 990), center: A(960, 990), right: A(1500, 990),
  };
  const ANAMES = { yourTable: ['yourTable', 'table'], childTable: ['childTable'], backTableL: ['backTableL', 'tableL'], backTableR: ['backTableR', 'tableR'], yourSeat: ['yourSeat', 'seat'],
    childSeat: ['childSeat', 'child'], mic: ['mic', 'micStand'], headTable: ['headTable', 'highTable'], bride: ['bride', 'highSeat1'], groom: ['groom', 'highSeat2'], cake: ['cake'], doors: ['doors', 'door'] };
  FW.an = function (c, name) {
    const r = c && c.sets && c.sets.weddingHall, as = r && r.anchorsSet;
    if (as) for (const n of (ANAMES[name] || [name])) if (as[n]) return Object.assign({}, FW.HALL[name] || {}, as[n]);
    return Object.assign({}, FW.HALL[name] || { x: 960, y: 990, s: 1 });
  };
  const HC = { wall: '#F4DEC2', wallSh: '#E6C9A5', panel: '#EFD4B4', floor: '#C98E62', floorSh: '#B77D53', parquet: '#E2AE78', parquetSh: '#CF9963', cloth: '#FFF8EC', clothSh: '#EFE2CC',
    gold: '#F4BF54', goldSh: '#DCA640', coral: '#E37F78', coralSh: '#C9665F', pink: '#F3A3B6', leaf: '#87A26A', leafSh: '#6F8C57', drape: '#FFF4E3', drapeSh: '#EBDCC6', teal: '#3A8594', tealSh: '#2F7280' };
  FW.HC = HC;
  function flowerBall(q, x, y, r, seed) {
    const R = FILM.rng('fw|fl' + seed), cols = [HC.coral, HC.cloth, HC.gold, HC.pink];
    for (let i = 0; i < 4; i++) { const a = i * 1.6 + 0.3; q.beginPath(); q.ellipse(x + Math.cos(a) * r * 0.8, y + Math.sin(a) * r * 0.6, r * 0.55, r * 0.22, a, 0, TAU); inked(q, HC.leaf, 2); }
    for (let i = 0; i < 6; i++) { const a = i / 6 * TAU + R(), d = i ? r * 0.5 : 0, fx = x + Math.cos(a) * d, fy = y + Math.sin(a) * d * 0.8, fr = r * (0.34 + R() * 0.1);
      ell(q, fx, fy, fr, fr); inked(q, cols[i % 4], 2); ell(q, fx, fy, fr * 0.35, fr * 0.35); q.fillStyle = cols[(i + 2) % 4]; q.fill(); }
  }
  FW.flowerBall = flowerBall;
  // a round banquet table: (T.x, T.y) the top's centre, rx, ry; the cloth falls to `foot` (the floor, or past the frame for the front row)
  function roundTable(q, T, foot, o) {
    o = o || {}; const lw = 4.5 * Math.max(0.6, T.s || 1);
    q.beginPath(); q.moveTo(T.x - T.rx, T.y); q.lineTo(T.x - T.rx * 1.02, foot); q.quadraticCurveTo(T.x, foot + T.ry * 0.8, T.x + T.rx * 1.02, foot); q.lineTo(T.x + T.rx, T.y); q.closePath(); inked(q, HC.cloth, lw);
    q.save(); q.clip(); q.fillStyle = HC.clothSh; q.fillRect(T.x + T.rx * 0.35, T.y, T.rx, foot - T.y + 80); q.strokeStyle = 'rgba(28,28,28,0.18)'; q.lineWidth = 2.5;
    for (let i = -3; i <= 3; i++) { q.beginPath(); q.moveTo(T.x + i * T.rx * 0.26, T.y + T.ry * 0.9); q.lineTo(T.x + i * T.rx * 0.3, foot + 20); q.stroke(); } q.restore();
    // a gold sash band below the top
    q.beginPath(); q.ellipse(T.x, T.y + T.ry * 0.5, T.rx * 1.005, T.ry * 0.95, 0, 0.08, Math.PI - 0.08); q.lineWidth = 10 * (T.s || 1); q.strokeStyle = HC.gold; q.stroke();
    ell(q, T.x, T.y, T.rx, T.ry); inked(q, HC.cloth, lw);
    if (o.setting !== false) for (const u of [-0.62, 0.62]) { ell(q, T.x + u * T.rx, T.y + T.ry * 0.25, T.rx * 0.17, T.ry * 0.3); inked(q, '#FFFFFF', 2.5); }
    if (o.vase !== false) { const vx = T.x + T.rx * 0.82, vy = T.y - T.ry * 0.1, s = T.s || 1; rr(q, vx - 12 * s, vy - 40 * s, 24 * s, 40 * s, 6 * s); inked(q, 'rgba(220,240,248,0.95)', 2.5); flowerBall(q, vx, vy - 52 * s, 26 * s, T.x); }
  }
  FW.roundTable = roundTable;
  function hallWall(q) {
    q.fillStyle = HC.wall; q.fillRect(0, 0, W, 712);
    q.strokeStyle = HC.wallSh; q.lineWidth = 4; for (let x = 60; x < W; x += 180) { q.strokeRect(x, 230, 120, 380); }
    q.save(); q.filter = 'blur(50px)'; q.fillStyle = 'rgba(255,240,210,0.55)'; ell(q, 960, 380, 620, 300); q.fill(); q.restore();
    // tall windows with soft evening light, the double doors at the left
    for (const x of [470, 1630]) { rr(q, x - 70, 160, 140, 420, 70); inked(q, '#F7C79A', 4.5); q.save(); rr(q, x - 70, 160, 140, 420, 70); q.clip(); q.fillStyle = '#F59B54'; ell(q, x, 600, 120, 120); q.fill(); q.restore(); line(q, x, 170, x, 580, 4); line(q, x - 70, 360, x + 70, 360, 4); }
    const D = FW.HALL.doors; rr(q, D.x - 110, 330, 220, 382, 10); inked(q, '#B9774B', 5); line(q, D.x, 336, D.x, 712, 4.5); for (const sd of [-1, 1]) { rr(q, D.x + sd * 56 - 30, 380, 60, 120, 8); inked(q, '#C98A55', 3); ell(q, D.x + sd * 16, 540, 7, 7); inked(q, HC.gold, 2.5); }
    rr(q, D.x - 130, 312, 260, 26, 8); inked(q, '#C98A55', 4);
    // a garland of lights along the top
    q.beginPath(); for (let i = 0; i <= 12; i++) { const x0 = -40 + i * 170; q.moveTo(x0, 40); q.quadraticCurveTo(x0 + 85, 110, x0 + 170, 40); } q.lineWidth = 4; q.strokeStyle = '#5A5550'; q.stroke();
    for (let i = 0; i < 12; i++) for (let j = 1; j < 4; j++) { const x0 = -40 + i * 170, u = j / 4, x = x0 + 170 * u, y = 40 + 2 * u * (1 - u) * 70; ell(q, x, y + 10, 9, 11); inked(q, '#FFE7A0', 2); }
  }
  function hallFloor(q, foot) {
    q.fillStyle = HC.floor; q.fillRect(0, 700, W, H - 700 + 60); line(q, 0, 700, W, 700, 5);
    q.strokeStyle = HC.floorSh; q.lineWidth = 3; for (let i = -10; i <= 10; i++) { q.beginPath(); q.moveTo(960 + i * 60, 700); q.lineTo(960 + i * 260, H + 40); q.stroke(); }
    const Dn = FW.HALL.dance; ell(q, Dn.x, Dn.y, 430, 74); inked(q, HC.parquet, 4.5); q.save(); ell(q, Dn.x, Dn.y, 430, 74); q.clip(); q.strokeStyle = HC.parquetSh; q.lineWidth = 3; for (let i = -12; i <= 12; i++) { q.beginPath(); q.moveTo(Dn.x + i * 40, Dn.y - 80); q.lineTo(Dn.x + i * 60, Dn.y + 80); q.stroke(); } q.restore();
  }
  function arch(q) {
    rr(q, 720, 120, 480, 600, 40); q.fillStyle = HC.drape; q.fill(); q.save(); rr(q, 720, 120, 480, 600, 40); q.clip(); q.fillStyle = HC.drapeSh; for (let x = 730; x < 1200; x += 60) q.fillRect(x + 30, 120, 16, 600); q.restore();
    q.beginPath(); q.moveTo(760, 700); q.lineTo(760, 370); q.arc(960, 370, 200, Math.PI, 0); q.lineTo(1160, 700); q.lineWidth = 26; q.strokeStyle = INK; q.stroke(); q.lineWidth = 16; q.strokeStyle = HC.leaf; q.stroke();
    for (let i = 0; i <= 14; i++) { const u = i / 14; let x, y; if (u < 0.3) { x = 760; y = 690 - u / 0.3 * 320; } else if (u > 0.7) { x = 1160; y = 370 + (u - 0.7) / 0.3 * 320; } else { const a = Math.PI + (u - 0.3) / 0.4 * Math.PI; x = 960 + Math.cos(a) * 200; y = 370 + Math.sin(a) * 200; } flowerBall(q, x, y, 30, i); }
  }
  function headTableBack(q) {
    const T = FW.HALL.headTable, x0 = T.x - T.w / 2, x1 = T.x + T.w / 2;
    rr(q, x0, T.y, T.w, 130, 6); inked(q, HC.cloth, 5); q.save(); rr(q, x0, T.y, T.w, 130, 6); q.clip(); q.fillStyle = HC.clothSh; q.fillRect(x0, T.y + 100, T.w, 30); q.restore();
    for (let i = 0; i < 6; i++) { const a = x0 + i * T.w / 6; q.beginPath(); q.moveTo(a, T.y + 8); q.quadraticCurveTo(a + T.w / 12, T.y + 60, a + T.w / 6, T.y + 8); q.lineWidth = 14; q.strokeStyle = INK; q.stroke(); q.lineWidth = 9; q.strokeStyle = HC.gold; q.stroke(); }
    rr(q, x0 - 10, T.y - 10, T.w + 20, 18, 6); inked(q, HC.cloth, 4); flowerBall(q, T.x, T.y - 22, 30, 99);
  }
  // the three-tier cake on its little round table; o.face 0..1 gives it a face (o.look, o.expr 'flat' | 'smile')
  FW.cake = function (q, x, y, s, o) {
    o = o || {}; q.save(); q.translate(x, y); q.scale(s, s); q.lineJoin = 'round';
    const tier = (w, h, yb, col) => { rr(q, -w / 2, yb - h, w, h, 14); inked(q, col, 5); q.beginPath(); for (let i = 0; i <= 8; i++) { const xx = -w / 2 + i * w / 8; if (i === 0) q.moveTo(xx, yb - h + 4); else q.quadraticCurveTo(xx - w / 16, yb - h + 26, xx, yb - h + 4); } q.lineWidth = 5; q.strokeStyle = '#FFFFFF'; q.stroke(); };
    tier(220, 96, 0, '#FFF8EC'); tier(164, 84, -96, '#FFF4E3'); tier(112, 72, -180, '#FFF8EC');
    for (const [fx, fy] of [[-70, -30], [60, -120], [-30, -200]]) { ell(q, fx, fy, 14, 14); inked(q, HC.coral, 3); }
    line(q, -16, -252, -8, -290, 4); line(q, 16, -252, 8, -290, 4); GFX.heart(q, -8, -300, 0.32, HC.coral); GFX.heart(q, 12, -296, 0.3, HC.gold);
    const fk = clamp(o.face || 0, 0, 1);
    if (fk > 0) { q.save(); q.globalAlpha *= fk; const lk = o.look || [0, 0];
      for (const sd of [-1, 1]) { const ex = sd * 30; ell(q, ex, -140, 13, 14); inked(q, '#FFFFFF', 3.5); ell(q, ex + 5 * lk[0], -137 + 4 * lk[1], 6, 7); q.fillStyle = INK; q.fill(); line(q, ex - 14, -162 + (o.expr === 'flat' ? sd * 2 : 0), ex + 14, -160 - (o.expr === 'flat' ? sd * 4 : 0), 4.5); }
      if (o.expr === 'smile') { q.beginPath(); q.arc(0, -118, 16, 0.2, Math.PI - 0.2); q.lineWidth = 4.5; q.strokeStyle = INK; q.stroke(); } else line(q, -16, -112, 16, -114, 4.5);
      q.restore(); }
    q.restore();
  };
  function hallBack(q) {
    hallWall(q); hallFloor(q); arch(q); headTableBack(q);
    const CK = FW.HALL.cake; roundTable(q, { x: CK.x, y: CK.y, rx: 120, ry: 26, s: 0.6 }, 712, { setting: false, vase: false });
    for (const k of ['backTableL', 'backTableR']) roundTable(q, FW.HALL[k], FW.HALL[k].y + 70);
    for (const k of ['yourTable', 'childTable']) roundTable(q, FW.HALL[k], H + 40, { vase: k === 'childTable' });
  }
  // cached at twice the frame's resolution so a camera can come in to about 2x and stay crisp
  const hallLayer = () => FILM.cache('fw|hall|back', q => { q.scale(2, 2); q.lineJoin = 'round'; q.lineCap = 'round'; hallBack(q); }, W * 2, H * 2);
  ART.PH_SETS.weddingHall = function (c, o) {
    stoodSet('weddingHall (stand-in)'); const g = c.g, aisle = clamp(o.aisle || 0, 0, 1);
    if (aisle > 0) aisleBack(g, aisle, c.t); else g.drawImage(hallLayer(), 0, 0, W, H);
    if (aisle <= 0) { const CK = FW.HALL.cake; FW.cake(g, CK.x, CK.y - 4, CK.s, { face: o.cakeFace, look: o.cakeLook, expr: o.cakeExpr });
      if (o.mic !== false) { const M = FW.HALL.mic; FW.prop(g, 'micStand', M.x + 70 * M.s, M.y, M.s, {}); } }
    if (o.dim) { g.save(); g.fillStyle = `rgba(30,20,40,${0.45 * o.dim})`; g.fillRect(-W, -H, 3 * W, 3 * H); g.restore(); }
    return { anchorsSet: FW.HALL, floorY: 700 };
  };
  ART.PH_FRONTS.weddingHall = function () { return { anchorsSet: FW.HALL }; };
  // the aisle stretched (the dolly zoom): the far end of the room shrinks toward the vanishing point while the near floor stays; more
  // tables line the lengthening runner
  function aisleBack(g, k, t) {
    const f = lerp(1, 0.22, ease.inOutCubic(k)), vp = [700, 640];
    g.save(); g.fillStyle = HC.floor; g.fillRect(-W, 0, 3 * W, 2 * H); g.restore();
    // the runner: from the near end to the far end
    const far = [vp[0] + (FW.HALL.mic.x - vp[0]) * f, vp[1] + (FW.HALL.mic.y - vp[1]) * f];
    g.beginPath(); g.moveTo(far[0] - 50 * f, far[1]); g.lineTo(far[0] + 50 * f, far[1]); g.lineTo(820, H + 40); g.lineTo(380, H + 40); g.closePath(); inked(g, '#C9443D', 5);
    g.save(); g.translate(vp[0], vp[1]); g.scale(f, f); g.translate(-vp[0], -vp[1]); g.drawImage(hallLayer(), 0, 0, W, 712, 0, 0, W, 712 / 2);
    g.restore();
    // the far room: wall, arch, head table, the mic stand, scaled about the vanishing point (cached half-res layer for speed)
    g.save(); g.translate(vp[0], vp[1]); g.scale(f, f); g.translate(-vp[0], -vp[1]);
    g.drawImage(hallLayer(), 0, 0, W * 2, 712 * 2, 0, 0, W, 712); line(g, -W, 700, 2 * W, 700, 5 / f);
    const M = FW.HALL.mic; FW.prop(g, 'micStand', M.x, M.y, M.s, {}); g.restore();
    // tables along the runner, nearer ones bigger (rows appear as the aisle lengthens)
    const n = 6; for (let i = n - 1; i >= 0; i--) { const u = (i + 0.5) / n, z = lerp(1, f, Math.pow(u, 0.7)); if (z > 0.98 && i) continue; const y = lerp(1000, far[1], Math.pow(u, 0.7)), dx = lerp(560, 420 * f, Math.pow(u, 0.7));
      for (const sd of [-1, 1]) roundTable(g, { x: lerp(600, far[0], Math.pow(u, 0.7)) + sd * dx, y, rx: 210 * z, ry: 40 * z, s: z }, y + 160 * z, { setting: false, vase: false }); }
  }
  FW.hall = (c, o) => c.set('weddingHall', o || {});
  FW.hallFront = (c, o) => c.setFront('weddingHall', o || {});

  // ================================================================ people at tables
  // clip to what stands above a table top (the region above its centre line, outside the top's ellipse): a figure behind the table
  FW.behind = function (c, T, fn) { const g = c.g; g.save(); g.beginPath(); g.rect(-6000, -6000, 14000, 6000 + T.y); g.ellipse(T.x, T.y, T.rx, T.ry, 0, 0, TAU); g.clip('evenodd'); const r = fn(); g.restore(); return r; };
  FW.behindLine = function (c, y, fn) { const g = c.g; g.save(); g.beginPath(); g.rect(-6000, -6000, 14000, 6000 + y); g.clip(); const r = fn(); g.restore(); return r; };
  // a guest seated behind a round table: drawn standing, lowered so the table top meets the waist, clipped at the top (o.x, o.s, o.rise 0..1
  // lifts them to standing; the kit's sit_eat, when it has it, sits on the seat instead)
  FW.SEAT_K = 0.47;
  FW.seated = function (c, role, T, o) {
    o = Object.assign({}, o || {}); const s = o.s || T.s || 1, x = o.x == null ? T.x : o.x, rise = clamp(o.rise || 0, 0, 1); delete o.rise;
    if (o.pose === 'sit_eat' && poseHas('sit_eat')) return FW.behind(c, T, () => FW.fig(c, role, Object.assign({ x, y: T.y + 300 * s, s, seatAt: { x, y: T.y + 40 * s } }, o)));
    const y = T.y + FW.SEAT_K * 800 * s * (1 - rise);
    return FW.behind(c, T, () => FW.fig(c, role, Object.assign({ x, y, s }, o)));
  };

  // ================================================================ the whole room, staged: the couple, the guests at their tables, the MC
  // o: cam, set (opts), you {pose, expr, ...} | false, youAt ('table' | 'mic' | {x, y}), mc {…} | false, guests: per-role overrides
  // {friend: {...}}, lookAt (every guest's eyes on one point), waiter {x, ...}, plate (your plate: {steam...} | false), child {...}
  FW.YOUR_TABLE = [['friend', -0.66, 0.9], ['aunt', 0.66, 0.9]];
  FW.CHILD_TABLE = [['uncle', -0.64, 0.94], ['cousin', 0.64, 0.92]];
  FW.BACK_L = [['mum', -0.5], ['g_a', 0.5]]; FW.BACK_R = [['g_b', -0.5], ['g_c', 0.5]];
  FW.hallScene = function (c, o) {
    o = o || {}; const t = c.t, gs = o.guests || {}, look = o.lookAt;
    const r = FW.hall(c, Object.assign({ mic: o.youAt !== 'mic' && !o.micGone }, o.set || {}));
    const G = (role, def) => Object.assign({}, def, look ? { lookAt: typeof look === 'function' ? look(role) : look } : {}, gs[role] || {});
    // the couple behind the head table
    const HT = FW.an(c, 'headTable'), B = FW.an(c, 'bride'), Gr = FW.an(c, 'groom');
    const couple = Object.assign({ bride: {}, groom: {} }, o.couple || {});
    FW.behindLine(c, HT.y + 2, () => { FW.fig(c, 'bride', Object.assign({ x: B.x, y: B.y, s: B.s, face: 1, expr: 'happy', look: [0.3, 0.1] }, G('bride', {}), couple.bride)); FW.fig(c, 'groom', Object.assign({ x: Gr.x, y: Gr.y, s: Gr.s, face: -1, expr: 'happy', look: [-0.3, 0.1] }, G('groom', {}), couple.groom)); });
    // the back tables
    for (const [key, list] of [['backTableL', FW.BACK_L], ['backTableR', FW.BACK_R]]) { const T = FW.an(c, key); list.forEach(([role, u], i) => FW.seated(c, role, T, Object.assign({ x: T.x + u * T.rx, s: T.s, face: u < 0 ? 1 : -1, expr: 'happy', phase: t * 1.4 + i }, G(role, {})))); }
    // the MC at the front with his hand mic (before you are called)
    if (o.mc) { const M = FW.an(c, 'mic'); FW.fig(c, 'mc', Object.assign({ x: M.x - 150 * M.s, y: M.y, s: M.s, face: 1, pose: 'mic_talk', expr: 'happy', look: [0.6, 0.1] }, o.mc)); }
    // the child's table
    const CT = FW.an(c, 'childTable'), CS = FW.an(c, 'childSeat');
    FW.CHILD_TABLE.forEach(([role, u, ks]) => FW.seated(c, role, CT, Object.assign({ x: CT.x + u * CT.rx, s: CS.s * ks, face: u < 0 ? 1 : -1, expr: 'happy' }, G(role, {}))));
    if (o.child !== false) FW.behind(c, CT, () => FW.child(c, Object.assign({ x: CS.x, y: CT.y + 200 * CS.s, s: CS.s, face: -1, expr: 'happy' }, look ? { lookAt: typeof look === 'function' ? look('child') : look } : {}, o.child || {})));
    // your table
    const YT = FW.an(c, 'yourTable'), YS = FW.an(c, 'yourSeat');
    FW.YOUR_TABLE.forEach(([role, u, ks]) => FW.seated(c, role, YT, Object.assign({ x: YT.x + u * YT.rx, s: YS.s * ks, face: u < 0 ? 1 : -1, expr: 'happy' }, G(role, {}))));
    let you = null;
    if (o.you !== false && (o.youAt || 'table') === 'table') you = FW.seated(c, 'you', YT, Object.assign({ x: YS.x, s: YS.s, face: 1, expr: 'happy' }, o.you || {}));
    else if (o.you !== false && typeof o.youAt === 'object') you = FW.fig(c, 'you', Object.assign({ x: o.youAt.x, y: o.youAt.y, s: o.youAt.s || 0.7, face: 1 }, o.you || {}));
    // the waiter crossing
    if (o.waiter) { const w = o.waiter; FW.fig(c, 'waiter', Object.assign({ y: 880, s: 0.78, face: 1, pose: 'walk', tray: true, expr: 'happy' }, w)); }
    if (o.youAt === 'mic' && o.you !== false) { const M = FW.an(c, 'mic'); you = FW.fig(c, 'you', Object.assign({ x: M.x, y: M.y, s: M.s, face: 1, pose: 'hold_mic', expr: 'worried' }, o.you || {})); FW.prop(c.g, 'micStand', M.x + 26 * M.s, M.y + 4, M.s, { mic: false }); }
    FW.hallFront(c, o.set || {});
    // the plates on the tables (yours with the rice gag)
    if (o.plate !== false) FW.plate(c, YS.x, YT.y + YT.ry * 0.42, 0.62 * YS.s, o.plate || {});
    FW.prop(c.g, 'plateRice', CS.x, CT.y + CT.ry * 0.42, 0.56 * CS.s, { steam: 0.6, t });
    return { set: r, you, YT, YS, CT, CS, HT };
  };
  // you at your table, closer: the camera on your table; o.cam {zoom, dx, dy}; the rest as hallScene
  FW.tableCam = function (c, o) { const YT = FW.an(c, 'yourTable'); o = o || {}; c.camera({ x: YT.x + (o.dx || 0), y: YT.y - 220 * YT.s + (o.dy || 0), zoom: o.zoom || 1.9 }); };
  FW.micCam = function (c, o) { const M = FW.an(c, 'mic'); o = o || {}; c.camera({ x: M.x + (o.dx || 0), y: M.y - 330 * M.s + (o.dy || 0), zoom: o.zoom || 1.7 }); };
  // guests' backs at the bottom of the frame (the audience in front of you at the mic), in screen space
  FW.audience = function (c, o) {
    o = o || {}; const g = c.g; c.screen(); const list = o.who || ['friend', 'uncle', 'aunt'], xs = o.xs || [260, 1000, 1700];
    list.forEach((role, i) => FW.fig(c, role, { x: xs[i], y: 1080 + 470, s: 1.05, face: i % 2 ? -1 : 1, view: 'back', pose: (o.pose && o.pose(i)) || 'stand', tag: false }));
    c.reset();
  };

  // ================================================================ the long walk: the dolly zoom down the aisle, and the desert road
  // the aisle stretching (k 0..1): you near the camera at the bottom-left, the mic far away down the runner
  FW.aisleShot = function (c, k, o) {
    o = o || {}; const t = c.t; const kitAisle = SK('weddingHall') && FW.setOptHas('weddingHall', 'aisle', 1);
    const r = FW.hall(c, { aisle: k, mic: true });
    if (kitAisle) stoodSet('');
    FW.fig(c, 'you', Object.assign({ x: 470, y: 1270, s: 1.15, face: 1, pose: 'stand', expr: 'scared', lookAt: [760, 500], tremble: 2 }, o.you || {}));
    return r;
  };
  // the desert road to the horizon (the stand-in for SETS.desertRoad): o.sign 0..1 (MIC 40 KM rises into view), o.scroll (the road's
  // dashes moving as you walk), o.t; anchors road (you, walking), sign
  FW.DESERT = { road: A(960, 1000, 1), sign: A(1460, 820, 1), horizon: A(960, 470) };
  ART.PH_SETS.desertRoad = function (c, o) {
    stoodSet('desertRoad (stand-in)'); const g = c.g, t = c.t, sc = o.scroll || 0, hz = 470;
    g.drawImage(FILM.cache('fw|desert', q => {
      const sky = q.createLinearGradient(0, 0, 0, hz); sky.addColorStop(0, '#F6B26B'); sky.addColorStop(1, '#FCE3B0'); q.fillStyle = sky; q.fillRect(0, 0, W, hz + 2);
      q.fillStyle = '#FFF1C8'; ell(q, 1460, 190, 90, 90); q.fill(); q.lineWidth = 5; q.strokeStyle = 'rgba(28,28,28,0.25)'; q.stroke();
      // far mesas
      q.beginPath(); q.moveTo(0, hz); q.lineTo(80, hz - 70); q.lineTo(260, hz - 74); q.lineTo(320, hz); q.moveTo(1500, hz); q.lineTo(1570, hz - 110); q.lineTo(1800, hz - 112); q.lineTo(1900, hz); q.closePath(); inked(q, '#E1985E', 4);
      const sand = q.createLinearGradient(0, hz, 0, H); sand.addColorStop(0, '#EFC27F'); sand.addColorStop(1, '#E4A863'); q.fillStyle = sand; q.fillRect(0, hz, W, H - hz); line(q, 0, hz, W, hz, 5);
      q.beginPath(); q.moveTo(950, hz); q.lineTo(970, hz); q.lineTo(1440, H + 20); q.lineTo(480, H + 20); q.closePath(); inked(q, '#7B7470', 5);
      for (const [x, y, s] of [[300, 760, 1], [1650, 640, 0.7], [180, 560, 0.5], [1760, 900, 1.2]]) { q.beginPath(); q.moveTo(x - 60 * s, y); q.quadraticCurveTo(x - 50 * s, y - 50 * s, x, y - 52 * s); q.quadraticCurveTo(x + 56 * s, y - 46 * s, x + 64 * s, y); q.closePath(); inked(q, '#C98C5A', 4); }
    }), 0, 0);
    // the centre dashes, moving toward you
    for (let i = 0; i < 12; i++) { const u = ((i / 12) + sc) % 1, p = Math.pow(u, 2.2), y = lerp(hz + 4, H + 60, p), w = lerp(2, 28, p), h = lerp(4, 90, p); rr(g, 960 - w / 2, y - h / 2, w, h, w / 2); g.fillStyle = '#FFF4DA'; g.fill(); }
    // heat shimmer above the road
    g.save(); g.globalAlpha = 0.45; g.strokeStyle = '#FFF8E4'; g.lineWidth = 4; for (let j = 0; j < 4; j++) { g.beginPath(); for (let x = 600; x <= 1320; x += 20) { const y = hz - 10 - j * 16 + Math.sin(x * 0.04 + t * 6 + j) * 5; if (x === 600) g.moveTo(x, y); else g.lineTo(x, y); } g.stroke(); } g.restore();
    // the sign
    const sk = clamp(o.sign == null ? 1 : o.sign, 0, 1);
    if (sk > 0) { const S = FW.DESERT.sign, rise = (1 - ease.outBack(sk, 1.6)) * 300; g.save(); g.translate(S.x, S.y + rise);
      line(g, -110, 0, -110, -300, 18); line(g, -110, 0, -110, -300, 9, '#9C6A48'); line(g, 110, 0, 110, -300, 18); line(g, 110, 0, 110, -300, 9, '#9C6A48');
      rr(g, -220, -420, 440, 180, 18); inked(g, C.teal, 6); rr(g, -206, -406, 412, 152, 12); g.lineWidth = 4; g.strokeStyle = '#FFFFFF'; g.stroke();
      text(g, 'MIC', 0, -362, { size: 64, weight: 900, color: '#FFFFFF', letter: 4 }); text(g, '40 KM', 0, -290, { size: 72, weight: 900, color: '#FFFFFF', letter: 2 }); g.restore(); }
    return { anchorsSet: FW.DESERT, floorY: 1000 };
  };
  FW.desert = (c, o) => c.set('desertRoad', o || {});

  // ================================================================ inside your head: the brain's little room
  // the cutaway: your skull's wall round the frame, a cosy room, two round eye windows on the right looking out at the hall, the EXIT door
  // at the back (left). o.door 0..1 (the door's swing, the kit's exitDoor card when it has it), o.blink (the windows' lids), o.view (the
  // windows show the hall softened). Returns the anchors {floor, door, eyes}.
  FW.HEAD = { floor: A(960, 900, 1.25), door: A(330, 880, 1), eye1: A(1530, 360), eye2: A(1640, 610), brainSpot: A(880, 900, 1.25) };
  FW.head = function (c, o) {
    o = o || {}; const g = c.g, t = c.t;
    g.drawImage(FILM.cache('fw|head|room', q => {
      q.lineJoin = 'round'; q.lineCap = 'round';
      q.fillStyle = '#F2D1BA'; q.fillRect(0, 0, W, H);
      // the skull's inner wall: a huge round room
      ell(q, 900, 560, 1180, 820); q.fillStyle = '#F7E0CC'; q.fill(); q.save(); q.filter = 'blur(40px)'; q.fillStyle = 'rgba(255,244,228,0.7)'; ell(q, 900, 420, 640, 360); q.fill(); q.restore();
      ell(q, 900, 560, 1180, 820); q.lineWidth = 60; q.strokeStyle = '#FCEBCB'; q.stroke(); q.lineWidth = 6; q.strokeStyle = INK; ell(q, 900, 560, 1150, 790); q.stroke();
      // a floorboard band and a round rug
      q.fillStyle = '#C99A7A'; q.fillRect(0, 900, W, 200); line(q, 0, 900, W, 900, 5); q.strokeStyle = '#B5856A'; q.lineWidth = 3; for (let x = -40; x < W; x += 120) { q.beginPath(); q.moveTo(x, 900); q.lineTo(x - 60, H); q.stroke(); }
      ell(q, 900, 960, 330, 46); inked(q, '#E37F78', 5); ell(q, 900, 960, 250, 32); q.lineWidth = 4; q.strokeStyle = '#F4BF54'; q.stroke();
      // a lamp and a little armchair: the brain lives here
      line(q, 1240, 900, 1240, 600, 8); q.beginPath(); q.moveTo(1180, 600); q.lineTo(1300, 600); q.lineTo(1270, 520); q.lineTo(1210, 520); q.closePath(); inked(q, '#F4BF54', 5);
      rr(q, 1100, 780, 190, 120, 30); inked(q, '#3A8594', 5); rr(q, 1080, 720, 230, 90, 30); inked(q, '#3A8594', 5);
      // a framed picture (a tiny hero) and a bookshelf
      rr(q, 560, 300, 170, 200, 10); inked(q, '#C98A55', 5); rr(q, 578, 318, 134, 164, 6); inked(q, '#BFDCE6', 3); ell(q, 645, 380, 30, 30); inked(q, '#FCEBCB', 3); rr(q, 615, 410, 60, 60, 20); inked(q, '#3A8594', 3);
    }), 0, 0);
    // the eye windows on the hall (round, with lids that blink)
    const bl = o.blink != null ? o.blink : FILM.blink(t, 1);
    for (const [k, r] of [['eye1', 120], ['eye2', 120]]) { const E = FW.HEAD[k];
      g.save(); ell(g, E.x, E.y, r, r); g.clip(); g.drawImage(FILM.cache('fw|head|view', q => { const fc = FW.fakeC(q, 0); FW.hallScene(fc, { mc: false, you: false }); }), E.x - r * 1.9, E.y - r * 1.1, r * 3.8, r * 2.14);
      if (bl > 0.5) { g.fillStyle = '#FCEBCB'; g.fillRect(E.x - r, E.y - r, 2 * r, 2 * r); } g.restore();
      ell(g, E.x, E.y, r, r); g.lineWidth = 26; g.strokeStyle = INK; g.stroke(); g.lineWidth = 16; g.strokeStyle = '#FFFFFF'; g.stroke();
      line(g, E.x - r, E.y, E.x + r, E.y, 6); line(g, E.x, E.y - r, E.x, E.y + r, 6); }
    // the EXIT door at the back wall
    const D = FW.HEAD.door; FW.card(c, 'exitDoor', { x: D.x, y: D.y, scale: 1, k: 1, open: o.door || 0, time: t });
    return FW.HEAD;
  };

  // ================================================================ crowds: rows of guests behind tables whose heads turn
  // two rows, back first, front-facing, seated behind long tables. o.lookAt: a point, or fn(role, i, x) -> point; o.pose / o.expr:
  // a name or fn(role, i); o.mouth: fn(role, i) -> 0..1; o.dy: fn(role, i) px; o.skip: roles left out; o.bg: fn(c) (default the
  // softened hall); o.tablesOnly.
  FW.CROWD = [
    { y: 600, s: 0.5, xs: [250, 560, 870, 1180, 1490, 1780], who: ['g_a', 'mum', 'g_b', 'cousin', 'g_c', 'g_d'] },
    { y: 880, s: 0.72, xs: [300, 760, 1180, 1620], who: ['friend', 'uncle', 'aunt', 'g_e'] },
  ];
  function longTable(g, y, s, x0, x1) {
    const d = 46 * s; g.beginPath(); g.moveTo(x0, y - d); g.lineTo(x1, y - d); g.lineTo(x1 + 30, y + 8); g.lineTo(x0 - 30, y + 8); g.closePath(); inked(g, HC.cloth, 4.5);
    rr(g, x0 - 30, y + 8, x1 - x0 + 60, 420 * s, 4); inked(g, HC.cloth, 4.5); g.save(); rr(g, x0 - 30, y + 8, x1 - x0 + 60, 420 * s, 4); g.clip(); g.fillStyle = HC.clothSh; for (let x = x0; x < x1; x += 120) g.fillRect(x + 60, y + 8, 20, 500 * s); g.restore();
    g.beginPath(); for (let x = x0 - 30; x <= x1 + 30; x += 110) { g.moveTo(x, y + 14); g.quadraticCurveTo(x + 55, y + 60 * s, x + 110, y + 14); } g.lineWidth = 9 * s + 4; g.strokeStyle = INK; g.stroke(); g.lineWidth = 9 * s; g.strokeStyle = HC.gold; g.stroke();
  }
  FW.crowd = function (c, o) {
    o = o || {}; const t = c.t, g = c.g; const skip = new Set(o.skip || []); const out = {};
    if (o.bg !== false) (o.bg || FW.softHall)(c);
    FW.CROWD.forEach((row, ri) => {
      const ys = row.y, s = row.s;
      FW.behindLine(c, ys - 46 * s + 6, () => row.who.forEach((role, i) => {
        if (skip.has(role)) return; const x = row.xs[i];
        const lk = typeof o.lookAt === 'function' ? o.lookAt(role, i + ri * 10, x) : o.lookAt;
        const pose = typeof o.pose === 'function' ? o.pose(role, i + ri * 10) : (o.pose || 'stand'), expr = typeof o.expr === 'function' ? o.expr(role, i + ri * 10) : (o.expr || 'happy');
        const fo = { x, y: ys + 0.42 * 800 * s + (o.dy ? o.dy(role, i + ri * 10) : 0), s, face: x < 960 ? 1 : -1, pose, expr, phase: t * 1.3 + i * 0.37 };
        if (lk) fo.lookAt = lk; if (o.mouth) fo.mouth = o.mouth(role, i + ri * 10); if (o.extra) Object.assign(fo, o.extra(role, i + ri * 10) || {});
        out[role] = FW.fig(c, role, fo);
      }));
      longTable(g, ys, s, 80, W - 80);
      if (o.onTable) o.onTable(ri, ys, s);
    });
    return out;
  };

  // ================================================================ the 2009 flashback and the kitchen
  // the classroom (the kit's school, o.sepia when it draws it); the frame toned sepia after the figures with FW.sepia
  FW.school = (c, o) => c.set('school', Object.assign({ view: 'class', sepia: true }, o || {}));
  FW.sepia = function (c, k) { if (k <= 0) return; c.after.push(g => { g.save(); g.setTransform(1, 0, 0, 1, 0, 0); g.globalCompositeOperation = 'saturation'; g.globalAlpha = 0.85 * k; g.fillStyle = '#808080'; g.fillRect(0, 0, W, H);
    g.globalCompositeOperation = 'multiply'; g.globalAlpha = 0.55 * k; g.fillStyle = '#E2BC8A'; g.fillRect(0, 0, W, H); g.globalCompositeOperation = 'source-over';
    const v = g.createRadialGradient(W / 2, H / 2, H * 0.45, W / 2, H / 2, H * 1.0); v.addColorStop(0, 'rgba(90,60,30,0)'); v.addColorStop(1, `rgba(90,60,30,${0.45 * k})`); g.globalAlpha = 1; g.fillStyle = v; g.fillRect(0, 0, W, H); g.restore(); }); };
  FW.kitchen = (c, o) => c.set('kitchen', Object.assign({ sink: true }, o || {}));

  // ================================================================ THE CLOCK: the running gag
  // screen space, one place and size every time (FW.CLOCK). The kit's speechClock does the entrance (o.k: it drops in on its cable, bounces,
  // swings and settles; 1..2 rises out); the engine feeds k from o.t0 and o.out so the entrance is the same every time.
  FW.CLOCK = { x: 1430, y: 430, scale: 0.78 };
  FW.clock = function (c, o) {
    o = o || {}; const t = c.t, t0 = o.t0 == null ? c.shot.at : o.t0; if (t < t0 - 0.01) return null;
    const k = seg(t, t0, t0 + 1.1) + (o.out != null ? seg(t, o.out, o.out + 0.55) : 0); if (k >= 2) return null;
    c.screen(); const r = FW.raw(c.g, 'speechClock', { x: o.x || FW.CLOCK.x, y: o.y || FW.CLOCK.y, scale: FW.CLOCK.scale, k, secs: o.secs, paused: o.paused, red: o.red, done: o.done, total: 180, time: t }, t); c.reset(); return r;
  };
  // the readout from a program: [[t, secs, 'run' | 'stop' | 'fast']...]: from each key it holds ('stop'), counts down a second a second
  // ('run'), or whirrs down fast to the next key's value ('fast')
  FW.clockSecs = function (t, prog) {
    let v = prog[0][1]; for (let i = 0; i < prog.length; i++) { const [tk, sk, mode] = prog[i]; if (t < tk) break; const nx = prog[i + 1];
      if (mode === 'run') v = Math.max(0, sk - (t - tk)); else if (mode === 'fast' && nx) v = lerp(sk, nx[1], seg(t, tk, nx[0], 'inOutSine')); else v = sk;
      if (nx && t >= nx[0]) continue; }
    return v;
  };
  FW.clockCues = function (S, o) {
    S.cue('clock_card', o.t0, { x: FW.CLOCK.x, what: 'THE CLOCK swings in on its cable' + (o.what ? ': ' + o.what : '') });
    (o.run || []).forEach(([a, b]) => S.bed('clock_tick', a, b, { x: FW.CLOCK.x, what: 'the clock ticking while it runs' }));
    if (o.pause != null) S.cue('stamp', o.pause, { x: FW.CLOCK.x + 160, what: 'the PAUSE badge slams on, the clock freezes' });
    if (o.out != null) S.cue('whoosh', o.out, { x: FW.CLOCK.x, what: 'the clock rises away' });
  };

  // ================================================================ cards: the kit's, else the stand-ins (drawn in the current transform)
  FW.card = function (c, name, o) { return FW.raw(c.g, name, Object.assign({}, o || {}), c.t); };
  FW.raw = function (g, name, o, time) {
    const f = SK(name); g.save(); let r = null, done = false;
    if (f && !o.standIn) { try { const ko = Object.assign({}, o, { time: o.time == null ? time : o.time }); r = f(g, ko) || null; done = true; } catch (e) { FILM.warn('SETS.' + name + ': ' + e.message); } }
    if (!done && F[name]) { stoodSet('card ' + name + ' (stand-in)'); try { r = F[name](g, Object.assign({ time }, o)) || null; } catch (e) { FILM.warn('FW.F.' + name + ': ' + e.message); } }
    else if (!done) { try { r = MUM.raw(g, name, o, time); } catch (e) { } }
    g.restore(); return r;
  };
  FW.has = name => !!SK(name);
  const F = FW.F = {};
  // the stand-ins' entrance: k 0..1 pops in (from 35%, overshoot), 1..2 lifts out and fades
  function enter(g, o) {
    const k = o.k == null ? 1 : o.k; if (k <= 0 || k >= 2) return false;
    const kin = clamp(k, 0, 1), kout = clamp(k - 1, 0, 1), e = kin >= 1 ? 1 : 0.35 + 0.65 * ease.outBack(kin, 1.8);
    g.translate(o.x == null ? 960 : o.x, (o.y == null ? 540 : o.y) - 50 * kout); if (o.rot) g.rotate(o.rot);
    const s = (o.scale || 1) * e; g.scale(s, s); g.globalAlpha *= clamp(kin * 4, 0, 1) * (1 - kout); g.lineJoin = 'round'; g.lineCap = 'round'; return true;
  }
  const shadowRR = (g, x, y, w, h, r) => { rr(g, x + 12, y + 16, w, h, r); g.fillStyle = 'rgba(70,32,16,0.22)'; g.fill(); };
  const tick = (g, x, y, s, col) => { g.save(); g.translate(x, y); g.scale(s, s); g.beginPath(); g.moveTo(-22, 2); g.lineTo(-6, 18); g.lineTo(24, -16); g.lineWidth = 11; g.strokeStyle = col || '#FFFFFF'; g.lineCap = 'round'; g.lineJoin = 'round'; g.stroke(); g.restore(); };
  const strike = (g, x0, x1, y, k, w) => { if (k <= 0) return; const xe = x0 + (x1 - x0) * ease.outCubic(clamp(k, 0, 1)); line(g, x0, y, xe, y - 8, (w || 14) + 7, INK); line(g, x0, y, xe, y - 8, w || 14, C.red); };
  const squig = (g, x, y, w, col) => { g.beginPath(); for (let i = 0; i <= 10; i++) { const xx = x + i * w / 10, yy = y + Math.sin(i * 1.7) * 5; if (!i) g.moveTo(xx, yy); else g.lineTo(xx, yy); } g.lineWidth = 7; g.strokeStyle = col || '#B9C4CC'; g.lineCap = 'round'; g.stroke(); };
  FW.tick = tick; FW.strike = strike;
  // ---- THE CLOCK (stand-in): a round stage clock on a cable, the readout in a dark panel, the red sweep, PAUSED, the bell at 0:00
  F.speechClock = function (g, o) {
    const k = o.k == null ? 1 : o.k; if (k <= 0 || k >= 2) return null; const kin = clamp(k, 0, 1), kout = clamp(k - 1, 0, 1), time = o.time || 0;
    const R = 300, secs = Math.max(0, o.secs == null ? 180 : o.secs), paused = clamp(o.paused === true ? 1 : o.paused || 0, 0, 1), done = clamp(o.done === true ? 1 : o.done || 0, 0, 1), red = clamp(o.red == null ? (secs <= 90 ? 1 : 0) : o.red, 0, 1);
    const drop = -(1 - ease.outBack(clamp(kin / 0.7, 0, 1), 1.3)) * 1200 - ease.inCubic(kout) * 1200, swing = kin < 1 ? 0.18 * Math.sin(kin * 14) * Math.pow(1 - kin, 1.3) : 0.008 * Math.sin(time * 1.4);
    g.translate(o.x == null ? 960 : o.x, -60); g.rotate(swing); g.translate(0, (o.y == null ? 470 : o.y) + 60 + drop); g.scale(o.scale || 1, o.scale || 1); g.lineJoin = 'round'; g.lineCap = 'round';
    line(g, 0, -1600, 0, -R - 20, 10); line(g, 0, -1600, 0, -R - 20, 4, '#7E868D');
    ell(g, 12, 18, R, R); g.fillStyle = 'rgba(70,32,16,0.25)'; g.fill();
    ell(g, 0, 0, R, R); inked(g, done ? C.gold : red > 0.5 ? C.red : C.orange, 8); ell(g, 0, 0, R - 40, R - 40); inked(g, '#FFFDF6', 5);
    const el = clamp(1 - secs / 180, 0, 1); g.beginPath(); g.moveTo(0, 0); g.arc(0, 0, R - 52, -Math.PI / 2, -Math.PI / 2 + TAU * el); g.closePath(); g.fillStyle = 'rgba(229,83,75,0.25)'; g.fill();
    for (let i = 0; i < 36; i++) { const a = i / 36 * TAU, l = i % 6 ? 16 : 34; line(g, Math.sin(a) * (R - 46), -Math.cos(a) * (R - 46), Math.sin(a) * (R - 46 - l), -Math.cos(a) * (R - 46 - l), i % 6 ? 4 : 7); }
    const ha = -Math.PI / 2 + TAU * el; line(g, 0, 0, Math.cos(ha) * (R - 70), Math.sin(ha) * (R - 70), 9, C.red);
    rr(g, -170, -10, 340, 170, 26); inked(g, '#26313A', 6);
    const mm = Math.floor(Math.ceil(secs - 1e-6) / 60), ss = Math.ceil(secs - 1e-6) % 60;
    text(g, mm + ':' + String(ss).padStart(2, '0'), 0, 78, { size: 160, weight: 900, color: done ? C.gold : paused > 0.5 ? '#A8E2EA' : red > 0.5 ? '#FF7466' : '#FFF3DC' });
    if (paused > 0) { g.save(); g.translate(R * 0.72, -R * 0.72); const e = ease.outBack(clamp(paused, 0, 1), 2); g.scale(e, e); ell(g, 0, 0, 74, 74); inked(g, C.navy, 6); for (const sd of [-1, 1]) { rr(g, sd * 20 - 11, -32, 22, 64, 6); g.fillStyle = '#FFFFFF'; g.fill(); } g.restore();
      g.save(); g.globalAlpha *= clamp(paused * 2, 0, 1); rr(g, -150, R + 30, 300, 100, 22); inked(g, C.navy, 6); text(g, 'PAUSED', 0, R + 82, { size: 64, weight: 900, color: '#FFFFFF', letter: 4 }); g.restore(); }
    if (done > 0) { g.save(); g.translate(0, -R - 6); g.rotate(Math.sin(time * 30) * 0.12 * done); GFX.bell(g, 0, -40, 1.3, 0); g.restore(); }
    rr(g, -170, -230, 340, 70, 20); g.fillStyle = 'rgba(28,28,28,0.08)'; g.fill(); text(g, 'stand-in', 0, -194, { size: 44, weight: 800, color: 'rgba(28,28,28,0.35)' });
    return { x: o.x, y: o.y, r: R * (o.scale || 1) };
  };
  // ---- MISTAKE n: a red card
  F.mistakeCard = function (g, o) {
    if (!enter(g, o)) return; const w = 700, h = 400, n = o.n || 1; shadowRR(g, -w / 2, -h / 2, w, h, 36); rr(g, -w / 2, -h / 2, w, h, 36); inked(g, C.red, 7); rr(g, -w / 2 + 18, -h / 2 + 18, w - 36, h - 36, 24); g.lineWidth = 5; g.strokeStyle = '#FFFFFF'; g.stroke();
    text(g, 'MISTAKE', 0, -70, { size: 110, weight: 900, color: '#FFFFFF', letter: 6 }); ell(g, 0, 86, 88, 88); inked(g, '#FFFFFF', 6); text(g, String(n), 0, 94, { size: 140, weight: 900, color: C.red });
  };
  // ---- PANIC: a yellow hazard label slapped on
  F.panicLabel = function (g, o) {
    if (!enter(g, o)) return; const w = 640, h = 230; shadowRR(g, -w / 2, -h / 2, w, h, 20); rr(g, -w / 2, -h / 2, w, h, 20); inked(g, C.gold, 7);
    g.save(); rr(g, -w / 2, -h / 2, w, h, 20); g.clip(); for (const sd of [-1, 1]) for (let i = 0; i < 4; i++) { const x = sd * (w / 2 - 50) + i * 26 * sd; g.beginPath(); g.moveTo(x - 10, -h / 2); g.lineTo(x + 10, -h / 2); g.lineTo(x + 10 - 120 * sd * 0.3, h / 2); g.lineTo(x - 10 - 120 * sd * 0.3, h / 2); g.closePath(); g.fillStyle = INK; g.fill(); } g.restore();
    text(g, 'PANIC', 0, 8, { size: 150, weight: 900, color: INK, letter: 8 });
  };
  // ---- the life ring: red and white, a rope, a RESCUE PLAN band
  F.lifeRing = function (g, o) {
    if (!enter(g, o)) return; const R = 250, r = 120, t = o.time || 0; g.rotate(0.04 * Math.sin(t * 1.6));
    ell(g, 14, 20, R, R); g.fillStyle = 'rgba(70,32,16,0.2)'; g.fill();
    g.beginPath(); g.arc(0, 0, R, 0, TAU); g.arc(0, 0, r, 0, TAU, true); inked(g, '#FFFFFF', 8);
    for (let i = 0; i < 4; i++) { const a0 = i / 4 * TAU + 0.4, a1 = a0 + TAU / 8; g.beginPath(); g.arc(0, 0, R, a0, a1); g.arc(0, 0, r, a1, a0, true); g.closePath(); inked(g, C.red, 6); }
    g.beginPath(); g.arc(0, 0, (R + r) / 2, 0, TAU); g.lineWidth = 6; g.setLineDash([26, 22]); g.strokeStyle = '#E3C38E'; g.stroke(); g.setLineDash([]);
    rr(g, -330, -60, 660, 120, 30); inked(g, C.teal, 7); text(g, 'RESCUE PLAN', 0, 4, { size: 76, weight: 900, color: '#FFFFFF', letter: 3 });
  };
  // ---- the photocopier: identical speeches spitting out (o.k progress: sheets fly to a stack)
  F.photocopier = function (g, o) {
    if (!enter(g, o)) return; const t = o.time || 0, p = o.k2 == null ? (o.copies == null ? t * 2.2 : o.copies) : o.k2;
    ell(g, 0, 250, 460, 40); g.fillStyle = 'rgba(70,32,16,0.2)'; g.fill();
    rr(g, -360, -40, 560, 290, 24); inked(g, '#E3E8EC', 7); rr(g, -380, -110, 600, 90, 18); inked(g, '#C9CED4', 7); rr(g, -330, -160, 500, 60, 14); inked(g, '#9AA3AA', 6);
    rr(g, -300, 40, 220, 60, 12); inked(g, '#3D3F48', 5); ell(g, 60, 70, 22, 22); inked(g, '#86E08F', 4); ell(g, 120, 70, 22, 22); inked(g, C.red, 4);
    rr(g, 200, 20, 120, 24, 6); inked(g, '#9AA3AA', 5);
    const sheet = (x, y, a) => { g.save(); g.translate(x, y); g.rotate(a); rr(g, -110, -140, 220, 280, 10); inked(g, '#FFFFFF', 5); text(g, 'SPEECH', 0, -94, { size: 48, weight: 900, color: C.teal }); for (let i = 0; i < 4; i++) squig(g, -80, -40 + i * 44, 160); g.restore(); };
    const n = Math.floor(p); for (let i = Math.max(0, n - 5); i < n; i++) sheet(460 + (i % 2) * 6, 170 - (i - n + 5) * 10, 0.02 * ((i % 3) - 1));
    const u = p - n; sheet(lerp(260, 460, ease.outCubic(u)), lerp(30, 170 - 50, ease.outCubic(u)) - Math.sin(u * Math.PI) * 120, lerp(-0.4, 0, u));
  };
  // ---- four identical speech bubbles in a row, ticked one by one (o.ticked 0..4, fractional draws the next)
  F.speechBubbleRow = function (g, o) {
    if (!enter(g, o)) return; const n = o.n || 4, tk = o.ticked || 0, gap = o.gap || 380;
    for (let i = 0; i < n; i++) { const x = (i - (n - 1) / 2) * gap, k = clamp(tk - i, 0, 1);
      g.beginPath(); g.roundRect(x - 160, -100, 320, 180, 40); g.moveTo(x - 30, 76); g.lineTo(x - 50, 130); g.lineTo(x + 20, 78); inked(g, '#FFFFFF', 6); line(g, x - 28, 78, x + 16, 78, 8, '#FFFFFF');
      for (let j = 0; j < 3; j++) squig(g, x - 110, -50 + j * 42, j === 2 ? 130 : 220, C.teal);
      if (k > 0) { g.save(); g.translate(x + 140, -96); const e = ease.outBack(k, 2.2); g.scale(e, e); ell(g, 0, 0, 44, 44); inked(g, C.teal, 5); tick(g, 0, 2, 1.25); g.restore(); } }
  };
  // ---- the #5 tag on a string
  F.numberTag = function (g, o) {
    if (!enter(g, o)) return; const t = o.time || 0; g.rotate(0.08 * Math.sin(t * 2.4)); line(g, 0, -170, 0, -90, 5);
    g.beginPath(); g.moveTo(-130, -90); g.lineTo(130, -90); g.lineTo(130, 110); g.lineTo(0, 170); g.lineTo(-130, 110); g.closePath(); g.save(); g.translate(10, 14); g.fillStyle = 'rgba(70,32,16,0.2)'; g.fill(); g.restore(); inked(g, '#FFF3C4', 7);
    ell(g, 0, -60, 14, 14); inked(g, '#FFFFFF', 4); text(g, '#' + (o.n == null ? 5 : o.n), 0, 50, { size: 140, weight: 900, color: C.red });
  };
  // ---- a karaoke bar: the line lights up letter by letter (o.k 0..1), a ball bounces over the lit edge
  F.lyricBar = function (g, o) {
    if (!enter(g, o)) return; const s = String(o.text || 'THE PREVIOUS SPEAKER SAID…'), k = clamp(o.k2 == null ? (o.lit || 0) : o.k2, 0, 1), t = o.time || 0;
    g.font = `900 64px ${FONT}`; const tw = g.measureText(s).width, w = Math.max(900, tw + 140), h = 150;
    shadowRR(g, -w / 2, -h / 2, w, h, 40); rr(g, -w / 2, -h / 2, w, h, 40); inked(g, '#26313A', 7);
    const x0 = -tw / 2; text(g, s, x0, 4, { size: 64, weight: 900, align: 'left', color: '#FFF3DC' });
    g.save(); g.beginPath(); g.rect(x0, -h / 2, tw * k, h); g.clip(); text(g, s, x0, 4, { size: 64, weight: 900, align: 'left', color: C.gold }); g.restore();
    const bx = x0 + tw * k, by = -h / 2 - 30 - Math.abs(Math.sin(t * 7)) * 34; ell(g, bx, by, 18, 18); inked(g, C.red, 4);
  };
  // ---- A FEW WORDS = 3, the 3 struck through (o.cross 0..1)
  F.fewWords = function (g, o) {
    if (!enter(g, o)) return; const w = 1100, h = 330, n = o.n == null ? 3 : o.n, cr = clamp(o.cross || 0, 0, 1);
    shadowRR(g, -w / 2, -h / 2, w, h, 36); rr(g, -w / 2, -h / 2, w, h, 36); inked(g, C.paper, 7);
    text(g, 'A FEW WORDS', -w / 2 + 70, 8, { size: 96, weight: 900, align: 'left', color: INK, letter: 2 }); text(g, '=', 230, 8, { size: 110, weight: 900, color: C.grey });
    if (n !== '' && n != null) text(g, String(n), 380, 14, { size: 190, weight: 900, color: C.teal });
    if (cr > 0) { const e = ease.outCubic(cr); line(g, 300, 90, 300 + 170 * e, 90 - 170 * e, 22, INK); line(g, 300, 90, 300 + 170 * e, 90 - 170 * e, 14, C.red); }
  };
  // ---- the endless scroll: a paper scroll unrolling down past the frame (o.len 0..1)
  F.endlessScroll = function (g, o) {
    if (!enter(g, o)) return; const len = clamp(o.len == null ? 1 : o.len, 0, 1), w = 560, full = 1400, h = 80 + full * ease.outCubic(len);
    g.save(); rr(g, -w / 2, -40, w, h, 6); inked(g, '#FFFBF0', 6); g.clip(); for (let i = 0; i * 64 < h; i++) squig(g, -w / 2 + 60, 40 + i * 64, i % 4 === 3 ? 260 : 440, '#C9B79A'); g.restore();
    rr(g, -w / 2 - 40, -80, w + 80, 76, 36); inked(g, '#E8D4AE', 6); ell(g, -w / 2 - 40, -42, 22, 38); inked(g, '#C9A26A', 5); ell(g, w / 2 + 40, -42, 22, 38); inked(g, '#C9A26A', 5);
    const by = -40 + h; rr(g, -w / 2 - 30, by - 30, w + 60, 64, 30); inked(g, '#E8D4AE', 6);
  };
  // ---- the sepia flashback frame with the year
  F.flashbackFrame = function (g, o) {
    if (!enter(g, o)) return; const w = 780, h = 520, t = o.time || 0; g.rotate(-0.04);
    shadowRR(g, -w / 2 - 30, -h / 2 - 30, w + 60, h + 60, 16); rr(g, -w / 2 - 30, -h / 2 - 30, w + 60, h + 60, 16); inked(g, '#8A5A3E', 8); rr(g, -w / 2, -h / 2, w, h, 8); inked(g, '#E9D4B0', 5);
    g.save(); rr(g, -w / 2, -h / 2, w, h, 8); g.clip(); const v = g.createRadialGradient(0, 0, 60, 0, 0, 480); v.addColorStop(0, 'rgba(255,240,210,0.6)'); v.addColorStop(1, 'rgba(120,80,40,0.5)'); g.fillStyle = v; g.fillRect(-w / 2, -h / 2, w, h);
    for (let i = 0; i < 6; i++) { const x = -w / 2 + ((i * 137 + Math.floor(t * 8) * 59) % w); line(g, x, -h / 2, x + 6, h / 2, 2, 'rgba(90,60,30,0.25)'); } g.restore();
    text(g, String(o.year || 2009), 0, 20, { size: 200, weight: 900, color: '#6E4A2E', letter: 8 });
  };
  // ---- an EXIT door: (0, 0) its foot; o.open 0..1 swings the leaf in, the dark doorway behind
  F.exitDoor = function (g, o) {
    const k = o.k == null ? 1 : o.k; if (k <= 0) return; g.translate(o.x || 0, o.y || 0); g.scale(o.scale || 1, o.scale || 1); g.lineJoin = 'round';
    const w = 300, h = 560, op = clamp(o.open || 0, 0, 1);
    rr(g, -w / 2 - 26, -h - 26, w + 52, h + 26, 8); inked(g, '#C98A55', 6); rr(g, -w / 2, -h, w, h, 4); inked(g, '#3A2E3A', 5);
    const lw2 = w * Math.cos(op * 1.35); g.beginPath(); g.moveTo(-w / 2, -h); g.lineTo(-w / 2 + lw2, -h + 20 * op); g.lineTo(-w / 2 + lw2, -20 * op); g.lineTo(-w / 2, 0); g.closePath(); inked(g, '#B9774B', 6);
    if (lw2 > 40) { ell(g, -w / 2 + lw2 - 34, -h / 2, 11, 11); inked(g, C.gold, 3.5); }
    rr(g, -130, -h - 130, 260, 92, 16); inked(g, C.teal, 6); text(g, 'EXIT', 0, -h - 82, { size: 66, weight: 900, color: '#FFFFFF', letter: 6 });
  };
  F.tumbleweed = function (g, o) { if (!enter(g, o)) return; TOLD.tumbleweed(g, 0, 0, 1.2, o.rot || 0); };
  // ---- the applause meter: a dial from 0 to MAX, o.lvl 0..1 the needle
  F.applauseMeter = function (g, o) {
    if (!enter(g, o)) return; const k = clamp(o.lvl == null ? 0.5 : o.lvl, 0, 1), R = 300;
    shadowRR(g, -R - 40, -R - 60, 2 * R + 80, R + 200, 40); rr(g, -R - 40, -R - 60, 2 * R + 80, R + 200, 40); inked(g, C.paper, 7);
    for (let i = 0; i < 5; i++) { const a0 = Math.PI + i / 5 * Math.PI, a1 = a0 + Math.PI / 5; g.beginPath(); g.arc(0, 40, R - 20, a0, a1); g.arc(0, 40, R - 90, a1, a0, true); g.closePath(); inked(g, ['#BFE0C9', '#C9E3B8', '#F4D58A', '#F5A454', C.red][i], 4); }
    const a = Math.PI + k * Math.PI; line(g, 0, 40, Math.cos(a) * (R - 40), 40 + Math.sin(a) * (R - 40), 14); ell(g, 0, 40, 26, 26); inked(g, '#3D3F48', 5);
    text(g, 'APPLAUSE', 0, 120, { size: 72, weight: 900, letter: 4 }); text(g, 'MAX', R - 70, -R + 60, { size: 48, weight: 900, color: C.red });
  };
  // ---- the word counter: n WORDS
  F.wordCounter = function (g, o) {
    if (!enter(g, o)) return; const w = 560, h = 300; shadowRR(g, -w / 2, -h / 2, w, h, 36); rr(g, -w / 2, -h / 2, w, h, 36); inked(g, '#26313A', 7);
    text(g, String(Math.round(o.n == null ? 48 : o.n)), 0, -18, { size: 170, weight: 900, color: '#FFF3DC' }); text(g, 'WORDS', 0, 98, { size: 64, weight: 900, color: C.gold, letter: 6 });
  };
  // ---- a stopwatch: o.secs on the readout
  F.stopwatch = function (g, o) {
    if (!enter(g, o)) return; const secs = o.secs == null ? 20 : o.secs, R = 220;
    rr(g, -34, -R - 70, 68, 56, 12); inked(g, '#3D3F48', 6); ell(g, 10, 14, R, R); g.fillStyle = 'rgba(70,32,16,0.2)'; g.fill(); ell(g, 0, 0, R, R); inked(g, C.teal, 9); ell(g, 0, 0, R - 34, R - 34); inked(g, '#FFFDF5', 5);
    g.beginPath(); g.moveTo(0, 0); g.arc(0, 0, R - 50, -Math.PI / 2, -Math.PI / 2 + TAU * clamp(secs / 60, 0, 1)); g.closePath(); g.fillStyle = 'rgba(58,133,148,0.25)'; g.fill();
    const s = Math.floor(secs); text(g, '0:' + String(s).padStart(2, '0'), 0, 10, { size: 130, weight: 900 });
  };
  // ---- the EARLY badge: a starburst
  F.earlyBadge = function (g, o) {
    if (!enter(g, o)) return; const t = o.time || 0; g.rotate(-0.12); g.beginPath(); for (let i = 0; i < 28; i++) { const a = i / 28 * TAU, r = i % 2 ? 200 : 240; g.lineTo(Math.cos(a) * r, Math.sin(a) * r); } g.closePath(); inked(g, C.gold, 7);
    ell(g, 0, 0, 170, 170); inked(g, C.teal, 6); text(g, 'EARLY', 0, 6, { size: 96, weight: 900, color: '#FFFFFF', letter: 4 }); GFX.sparkles(g, 0, 0, 260, t, 6, '#FFFFFF');
  };
  // ---- ten bullet points collapsing into one (o.col 0..1)
  F.bulletCollapse = function (g, o) {
    if (!enter(g, o)) return; const k = ease.inOutCubic(clamp(o.col == null ? 0 : o.col, 0, 1)), w = 900, h = 820;
    shadowRR(g, -w / 2, -h / 2, w, h, 30); rr(g, -w / 2, -h / 2, w, h, 30); inked(g, C.paper, 7);
    for (let i = 0; i < 10; i++) { const y0 = -h / 2 + 80 + i * 70, y = lerp(y0, 0, k), a = i === 4 ? 1 : 1 - clamp(k * 1.4, 0, 1); if (a <= 0) continue; g.save(); g.globalAlpha *= a;
      ell(g, -w / 2 + 90, y, 16, 16); inked(g, C.teal, 4); squig(g, -w / 2 + 130, y, 520 + ((i * 97) % 160), '#B9C4CC'); g.restore(); }
    if (k > 0.6) { const a = clamp((k - 0.6) / 0.4, 0, 1); g.save(); g.globalAlpha *= a; ell(g, -w / 2 + 90, 0, 26, 26); inked(g, C.red, 5); rr(g, -w / 2 + 140, -26, 600, 52, 26); inked(g, '#FFE7A0', 4); g.restore(); }
  };
  // ---- two name tags (the couple)
  F.nameTags = function (g, o) {
    if (!enter(g, o)) return; const names = o.names || ['MAYA', 'LEO'], t = o.time || 0;
    names.forEach((nm, i) => { g.save(); g.translate((i - (names.length - 1) / 2) * 470, 0); g.rotate((i ? 0.06 : -0.06) + 0.03 * Math.sin(t * 2 + i)); shadowRR(g, -200, -130, 400, 260, 24);
      rr(g, -200, -130, 400, 260, 24); inked(g, '#FFFFFF', 6); g.save(); rr(g, -200, -130, 400, 260, 24); g.clip(); g.fillStyle = i ? C.teal : C.coral; g.fillRect(-200, -130, 400, 80); g.restore(); rr(g, -200, -130, 400, 260, 24); inked(g, null, 6);
      ell(g, 0, -90, 12, 12); g.fillStyle = '#FFFFFF'; g.fill(); text(g, nm, 0, 48, { size: 96, weight: 900, letter: 3 }); g.restore(); });
  };
  // ---- the bell ringing (for the next rescue plan)
  F.bellRing = function (g, o) {
    if (!enter(g, o)) return; const t = o.time || 0; ell(g, 0, 0, 230, 230); inked(g, C.paper, 7); GFX.bell(g, 0, 10, 2.2, Math.sin(t * 9) * 0.22);
    for (const sd of [-1, 1]) for (let i = 0; i < 2; i++) { g.beginPath(); g.arc(0, 0, 150 + i * 30, -Math.PI / 2 + sd * 0.5 - 0.25, -Math.PI / 2 + sd * 0.5 + 0.25); g.lineWidth = 7; g.strokeStyle = INK; g.stroke(); }
  };
  // ---- all eggs in one basket: a basket shaped like a phone, full of app-icon eggs
  F.basketPhone = function (g, o) {
    if (!enter(g, o)) return; const t = o.time || 0; ell(g, 0, 300, 330, 40); g.fillStyle = 'rgba(70,32,16,0.2)'; g.fill();
    g.beginPath(); g.moveTo(-260, -40); g.quadraticCurveTo(-262, 0, -250, 220); g.quadraticCurveTo(-240, 290, -160, 290); g.lineTo(160, 290); g.quadraticCurveTo(240, 290, 250, 220); g.quadraticCurveTo(262, 0, 260, -40); g.closePath(); inked(g, '#D9A06E', 7);
    g.save(); g.clip(); g.strokeStyle = '#B97D4F'; g.lineWidth = 6; for (let y = -20; y < 300; y += 40) { g.beginPath(); g.moveTo(-270, y); g.lineTo(270, y); g.stroke(); } for (let x = -260; x < 270; x += 46) { g.beginPath(); g.moveTo(x, -40); g.lineTo(x + 10, 300); g.stroke(); } g.restore();
    const cols = ['#E5534B', '#F4BF54', '#7BAFE1', '#5FAF6E', '#B8A4E3', '#F5A454', '#3A8594', '#F3A3B6'];
    for (let i = 0; i < 8; i++) { const x = -180 + (i % 4) * 120, y = -80 - Math.floor(i / 4) * 90 + Math.sin(t * 2 + i) * 4; g.save(); g.translate(x, y); g.rotate((i % 3 - 1) * 0.15); rr(g, -48, -48, 96, 96, 26); inked(g, cols[i], 5); ell(g, 0, 0, 20, 20); g.fillStyle = 'rgba(255,255,255,0.75)'; g.fill(); g.restore(); }
    g.beginPath(); g.moveTo(-262, -40); g.quadraticCurveTo(-200, -20, 0, -20); g.quadraticCurveTo(200, -20, 262, -40); g.lineWidth = 14; g.strokeStyle = INK; g.stroke(); g.lineWidth = 8; g.strokeStyle = '#C98A55'; g.stroke();
    // the handle, a phone's rounded frame
    g.beginPath(); g.moveTo(-230, -40); g.quadraticCurveTo(-230, -330, 0, -330); g.quadraticCurveTo(230, -330, 230, -40); g.lineWidth = 26; g.strokeStyle = INK; g.stroke(); g.lineWidth = 16; g.strokeStyle = '#3D3F48'; g.stroke();
    rr(g, -40, -346, 80, 18, 9); g.fillStyle = '#7BAFE1'; g.fill();
  };
  // ---- a pumping heart
  F.heartThump = function (g, o) { if (!enter(g, o)) return; const t = o.time || 0, b = FW.beat(t, o.bpm || 150); GFX.heart(g, 0, 0, 4 * (1 + 0.22 * b), C.red); for (const sd of [-1, 1]) for (let i = 0; i < 2; i++) line(g, sd * (200 + i * 40), -100 + i * 60, sd * (250 + i * 40 + 40 * b), -140 + i * 60, 8); };

  // ================================================================ small staging
  // a spotlight from above onto (x, floor y), k 0..1; o.dark dims the rest of the frame (world space)
  FW.spot = function (c, x, y, k, o) {
    if (k <= 0) return; o = o || {}; const g = c.g, w0 = o.w0 || 80, w1 = o.w1 || 300, top = o.top == null ? -400 : o.top;
    if (o.dark) { g.save(); g.fillStyle = `rgba(20,16,30,${o.dark * k})`; g.beginPath(); g.rect(-3000, -3000, 8000, 8000); g.moveTo(x - w0, top); g.lineTo(x - w1, y); g.ellipse(x, y, w1, 50, 0, Math.PI, 0, true); g.lineTo(x + w0, top); g.closePath(); g.fill('evenodd'); g.restore(); }
    g.save(); g.globalCompositeOperation = 'screen'; g.globalAlpha = k;
    const gr = g.createLinearGradient(0, top, 0, y); gr.addColorStop(0, 'rgba(255,244,210,0.75)'); gr.addColorStop(1, 'rgba(255,244,210,0.25)');
    g.fillStyle = gr; g.beginPath(); g.moveTo(x - w0, top); g.lineTo(x + w0, top); g.lineTo(x + w1, y); g.lineTo(x - w1, y); g.closePath(); g.fill();
    ell(g, x, y, w1, 50); g.fillStyle = 'rgba(255,240,200,0.6)'; g.fill(); g.restore();
  };
  // a context for drawing a whole scene into a cache canvas (blurred backdrops, the eye windows)
  FW.fakeC = function (q, t) { const fc = { g: q, t: t || 0, lt: 0, st: 0, sets: {}, after: [], _cam: null, shot: { at: 0 } }; fc.fig = (w, o) => ART.fig(fc, w, o || {}); fc.set = (n, o) => ART.set(fc, n, o || {}); fc.setFront = (n, o) => ART.setFront(fc, n, o || {}); fc.anchor = (s, n, fb) => ART.anchor(s, n, fb, fc); fc.camera = () => { }; fc.reset = () => { }; fc.screen = () => { }; return fc; };
  // a soft veil and blur of any room (the sincere beats, the end screen), cached
  FW.soften = function (c, key, draw, blur, veil) { const cv = FILM.cache('fw|soft|' + key, q => { q.filter = `blur(${blur == null ? 10 : blur}px)`; draw(q); q.filter = 'none'; q.fillStyle = `rgba(255,246,230,${veil == null ? 0.35 : veil})`; q.fillRect(0, 0, W, H); }); c.g.drawImage(cv, 0, 0); };
  FW.softHall = function (c, veil, blur) { FW.soften(c, 'hall|' + (veil == null ? 0.35 : veil) + '|' + (blur == null ? 12 : blur), q => { const fc = FW.fakeC(q, 0); FW.hallScene(fc, { mc: false, you: false, plate: false }); }, blur == null ? 12 : blur, veil); };
  // the hall without people, blurred (behind crowds, whose own guests are drawn sharp)
  FW.softRoom = function (c) { FW.soften(c, 'room', q => { const fc = FW.fakeC(q, 0); ART.set(fc, 'weddingHall', {}); }, 14, 0.3); };
  // freeze the frame the timeline showed at t (drained grey), for "Quick pause"
  FW.freeze = function (c, key, at, k) { const cv = FILM.cache('fw|freeze|' + key, q => { FILM.drawShotTime(q, at); }); const g = c.g; g.save(); g.setTransform(1, 0, 0, 1, 0, 0); g.drawImage(cv, 0, 0); g.restore(); if (k > 0) YC.drain(c, k); };
  // a framed inset (a memory beside you at the mic): rect [x, y, w, h] in screen px, its scene drawn by fn() through a camera {x, y, zoom}
  FW.panel = function (c, rect, cam, k, fn, o) {
    o = o || {}; if (k <= 0) return; const g = c.g, [px, py, pw, ph] = rect, e = ease.outBack(clamp(k, 0, 1), 1.5), a = clamp(k * 4, 0, 1);
    c.screen(); g.save(); g.globalAlpha *= a; g.translate(px + pw / 2, py + ph / 2); g.scale(0.85 + 0.15 * e, 0.85 + 0.15 * e); g.rotate(o.rot || 0); g.translate(-(px + pw / 2), -(py + ph / 2));
    rr(g, px + 12, py + 16, pw, ph, 30); g.fillStyle = 'rgba(70,32,16,0.25)'; g.fill();
    g.save(); rr(g, px, py, pw, ph, 30); g.clip(); g.fillStyle = '#F7E7CE'; g.fillRect(px, py, pw, ph); const z = (cam.zoom || 1) * pw / W; g.translate(px + pw / 2, py + ph / 2); g.scale(z, z); g.translate(-cam.x, -cam.y);
    const saved = c.camera, savedReset = c.reset, M = g.getTransform(); c.camera = () => g.setTransform(M); c.reset = () => g.setTransform(M); c._cam = null;
    try { fn(); } finally { c.camera = saved; c.reset = savedReset; }
    g.restore(); rr(g, px, py, pw, ph, 30); g.lineWidth = 9; g.strokeStyle = o.border || INK; g.stroke(); g.restore(); c.reset();
  };
  // a comment bubble (the closing question): o.text typed in with o.type 0..1
  FW.comment = function (g, x, y, s, o) {
    o = o || {}; const k = clamp(o.k == null ? 1 : o.k, 0, 1); if (k <= 0) return; g.save(); g.translate(x, y + (1 - ease.outCubic(k)) * 60); g.scale(s, s); g.globalAlpha *= clamp(k * 3, 0, 1);
    const w = 900, h = 330; rr(g, -w / 2 + 12, -h / 2 + 16, w, h, 40); g.fillStyle = 'rgba(70,32,16,0.22)'; g.fill();
    g.beginPath(); g.roundRect(-w / 2, -h / 2, w, h, 40); g.moveTo(-w / 2 + 90, h / 2 - 4); g.lineTo(-w / 2 + 40, h / 2 + 80); g.lineTo(-w / 2 + 180, h / 2 - 4); inked(g, '#FFFFFF', LW() + 1);
    g.beginPath(); g.moveTo(-w / 2 + 96, h / 2 - 3); g.lineTo(-w / 2 + 174, h / 2 - 3); g.lineWidth = 9; g.strokeStyle = '#FFFFFF'; g.stroke();
    ell(g, -w / 2 + 90, -h / 2 + 90, 46, 46); inked(g, '#E5933B', 4); text(g, 'A', -w / 2 + 90, -h / 2 + 94, { size: 50, weight: 900, color: '#FFFFFF' });
    text(g, '@viewer', -w / 2 + 160, -h / 2 + 76, { size: 44, weight: 900, align: 'left', color: C.grey });
    const lines = o.lines || [String(o.text || '')], total = lines.join('').length, shown = Math.round(total * clamp(o.type == null ? 1 : o.type, 0, 1)); let used = 0;
    lines.forEach((ln, i) => { const part = ln.slice(0, Math.max(0, shown - used)); used += ln.length; text(g, part, -w / 2 + 60, 10 + i * 82, { size: 64, weight: 900, align: 'left' }); });
    g.restore();
  };
  // a pill label in world space, sliding in (no squash pop)
  FW.tag = (c, x, y, label, t0, o) => STAGE.tag(c, x, y, label, Object.assign({ t0, anim: 'slide', from: 160 }, o || {}));
  // motion lines around a loud thing (sound rings): concentric arcs pulsing out from (x, y)
  FW.rings = function (g, x, y, r, t, k) { if (k <= 0) return; g.save(); g.lineCap = 'round'; for (let i = 0; i < 3; i++) { const u = (t * 2.4 + i / 3) % 1; g.globalAlpha = k * (1 - u); g.lineWidth = 10 * (1 - u) + 3; g.strokeStyle = INK;
    for (const sd of [-1, 1]) { g.beginPath(); g.arc(x, y, r + u * r * 1.2, sd > 0 ? -0.6 : Math.PI - 0.6, sd > 0 ? 0.6 : Math.PI + 0.6); g.stroke(); } } g.restore(); };
  // a giant cartoon hand clapping (screen space, the near pair): (x, y) where the palms meet, k 0..1 apart..together
  FW.bigHand = function (g, x, y, s, side, k) {
    g.save(); g.translate(x + side * (40 + 220 * (1 - k)), y); g.scale(side * s, s); g.rotate(-0.25 + 0.2 * k);
    rr(g, -10, -120, 150, 240, 60); inked(g, '#FCEBCB', 7); for (let i = 0; i < 4; i++) { rr(g, -10 + i * 34, -230 + Math.abs(i - 1.5) * 18, 36, 140, 18); inked(g, '#FCEBCB', 6); }
    rr(g, 110, -60, 60, 120, 30); inked(g, '#FCEBCB', 6); rr(g, 40, 100, 130, 200, 30); inked(g, C.teal, 7); g.restore();
  };

  // ================================================================ the end screen
  // the hall softened behind the right two-thirds, you small at the left with an idle loop, your plate on a little table beside you
  FW.endScreen = function (c, o) {
    o = o || {}; const t = c.t, g = c.g; FW.softHall(c, 0.5, 14);
    const waving = o.waveUntil != null && t < o.waveUntil;
    const idle = { dy: -FILM.breath(t, 1) * 2.6, nod: 0.18 * FILM.wob(t, 0.3, 23), turn: 0.08 + 0.14 * FILM.wob(t, 0.15, 29) };
    rr(g, 500, 760, 240, 22, 8); inked(g, '#FFF8EC', 5); line(g, 540, 782, 530, 1000, 10); line(g, 700, 782, 710, 1000, 10);
    FW.prop(g, 'plateRice', 620, 752, 0.62, { steam: 0, cold: true, t });
    return FW.you(c, Object.assign({ x: 330, y: 1000, s: 0.78, face: 1, pose: waving ? 'wave' : 'stand', expr: waving ? 'happy' : 'sweet', look: waving ? [0, 0] : [0.4, 0.2], phase: t * 1.4 }, idle));
  };
})(window);
