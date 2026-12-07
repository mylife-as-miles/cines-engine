/* POV: YOUR ENTIRE LIFE STARTS NEXT MONDAY — this video's staging (global MON) and the stand-ins for the kit pieces the Characters and
   Sets agents are drawing now (design/TEAM.md, the contract). Every stand-in is guarded as in the earlier episodes (film/mum.js): when
   kit/pov.js has the id, pose, holding, outfit, option or POV.PROPS.<prop>, or kit/sets.js has SETS.<name> (or the set draws the option),
   the kit's piece draws and the stand-in steps aside, so each lands without a sequence edit. strip.js lists the stand-ins still drawing.

   Figures: MON.you(c, o) draws the role 'you' (ART.YOU = 'hero': Tuesday you), with stand-ins for outfit 'pajamas', hat 'grad_cap',
     glasses 'reading' (a recoloured hero variant: ART.VARIANTS) and the poses juggle, brace, strike, spring, drink, whiteboard, touch_gate.
     MON.monday(c, o): Monday you ('monday_you'; o.glow 0..1 the gold rim light, o.dotted 0..1 the IMAGINARY outline, o.unzip 0..1 the
     tracksuit opening on Fear; until the kit draws him, the hero in a gold-and-cream tracksuit with a headband and a glint).
     MON.brain(c, o): the brain (o.outfit 'cardigan' | 'bodyguard', o.hold 'mug' | 'sip', o.pose stand | wave | nod | tuck | arms_wide, o.glasses,
     o.talk). MON.fear(c, o): Fear (o.pose 'wave' | 'stand'). MON.fig(c, who, o) routes any of them; all return the figure with A (anchors).
   Sets: MON.living(c, o) (o.mess 0..1, the wall calendar: o.cal {ring, circle, glow, today} drawn in the calendar slot), MON.sofa(c, so, fo),
     MON.bedroom / MON.bed (you in bed, the duvet o.duvet, the alarm clock on the bedside table), MON.hall / hallFront (the arrivals hall:
     o.carpet 0..1, items on the welcome table), MON.museum / museumFront (o.glow), MON.desk / deskFront (o.tod 'evening' | 'night'),
     MON.street(c, o) (the houses street with the front gate). Each falls back to a labelled stand-in room while the kit lacks it.
   The running gag: MON.board(c, o) is the ARRIVALS board (SETS.arrivals), the same entrance every time: it drops in from the top at o.t0
     with a clatter of flaps (cue board_flap), MONDAY YOU on the top row; o.state ('expected' | 'arriving' | 'postponed' | 'due' | 'x40' |
     'never' | 'arrived'), o.prev and o.tFlip flip the status cells; o.tReason the DUE TO MONDAY row; o.out lifts it away. MON.boardShot(c, o)
     is the board over the arrivals hall (one place for the gag). MON.BOARD fixes its place and width.
   Cards: MON.card(c, name, o): SETS[name] or the stand-in (timer, inbox, legend, checklist, videoGrid, domainCard, cart, appDownload,
     receiptLong, progressBags, reminder, pauseIcon, scoreCards, bigBlock, typedLine, heroBadge, stepStone, trap, arrivals); the kit's own
     stepCard, subscribeButton, commentJar, scales, vault, calendar as they are. o.x, o.y, o.scale, o.k (0..1 in, 1..2 out), o.time.
   Props: MON.prop(g, name, x, y, s, o): POV.PROPS[name] (alarmClock, ringLight, gymClothes, shoebox, trainers, suitcase, cereal, leaf,
     cricket, marker) or the stand-in. MON.dream, MON.spot (a spotlight), MON.glint, MON.hand (your hand with a marker), MON.endScreen.
   Flat fills, thick even ink, the series palette; deterministic (no Math.random, no clock). Text at least 44 px tall (64 px for titles). */
(function (global) {
  'use strict';
  const FILM = global.FILM, ART = global.ART, GFX = global.GFX, STAGE = global.STAGE, YC = global.YC, MUM = global.MUM;
  const W = FILM.WIDTH, H = FILM.HEIGHT, TAU = Math.PI * 2, INK = '#1c1c1c';
  const { rr, inked, text } = GFX; const { clamp, seg, ease, lerp } = FILM;
  const FONT = GFX.FONT;
  const LW = () => (global.POV && global.POV.LW && global.POV.LW.figure) || 5;
  const SK = name => (typeof global.SETS !== 'undefined' && global.SETS && typeof global.SETS[name] === 'function') ? global.SETS[name] : null;
  const POVk = () => (typeof global.POV !== 'undefined' && global.POV && typeof global.POV.figure === 'function') ? global.POV : null;
  const ell = (g, x, y, rx, ry, rot) => { g.beginPath(); g.ellipse(x, y, Math.max(0.1, rx), Math.max(0.1, ry), rot || 0, 0, TAU); };
  const line = (g, x0, y0, x1, y1, w, col) => { g.beginPath(); g.moveTo(x0, y0); g.lineTo(x1, y1); g.lineWidth = w || LW(); g.strokeStyle = col || INK; g.lineCap = 'round'; g.stroke(); };
  const MON = global.MON = { SK };
  const stood = k => { ART.placeholders.fig[k] = 1; };
  const stoodSet = k => { ART.placeholders.set[k] = 1; };
  MON.C = { gold: '#DDA23A', goldSh: '#BF862A', goldLight: 'rgba(255,214,130,', cream: '#FFF1D6', creamSh: '#EAD8B6', pink: '#F3A3B6', pinkSh: '#E0849C', pinkLine: '#BE5F79',
    lav: '#B8A4E3', lavSh: '#9C86CC', teal: '#3A8594', tealPale: '#CFE9F1', red: '#D9443B', paper: '#FFFAF0', paperSh: '#F1E6D2',
    board: '#2A2C35', tile: '#3A3D4A', tileSh: '#30333E', flap: '#FFE7B3', carpet: '#C8413B', carpetSh: '#A5332E', wood: '#B9774B', woodSh: '#9A5E3A', grey: '#7B848C' };
  const C = MON.C;
  MON.k = (t, t0, d) => seg(t, t0, t0 + (d || 0.4));
  MON.WIPE = { type: 'wipe', dir: 'right' }; MON.WIPE_L = { type: 'wipe', dir: 'left' };

  // ================================================================ what the kits draw
  const castHas = id => { const P = POVk(); return !!(P && P.CAST && P.CAST[id]); };
  MON.castHas = castHas;
  MON.povHas = (kind, name) => MUM.povHas(kind, name);
  const F_ = () => { const P = POVk(); return (P && P.FEATURES) || {}; };
  MON.optHas = name => { const F = F_(); return Array.isArray(F.opts) && F.opts.includes(name); };
  const outfitHas = name => { const P = POVk(); if (!P) return false; if (typeof P.supports === 'function' && P.supports('outfit', name)) return true; return !!(P.OUTFITS && (Array.isArray(P.OUTFITS) ? P.OUTFITS.includes(name) : P.OUTFITS[name])); };
  // does POV.figure draw this option? The kit's list when it names it; else a one-off probe: the figure drawn small with and without it
  const fprobes = {};
  MON.figOptHas = function (who, opt, val, base) {
    const P = POVk(); if (!P) return false; const F = F_();
    const key = who + '|' + opt + '|' + JSON.stringify(val) + '|' + JSON.stringify(base || {}); if (key in fprobes) return fprobes[key];
    const draw = o => { const cv = FILM.makeCanvas(200, 240); const g = cv.getContext('2d'); try { P.figure(g, who, Object.assign({ x: 100, y: 228, scale: 0.17, pose: 'stand', expr: 'neutral', blink: 0, mouth: 0, shadow: null, glow: 0 }, base || {}, o)); } catch (e) { } return g.getImageData(0, 0, 200, 240).data; };
    const a = draw({ [opt]: val }), b = draw({}); let d = 0;
    for (let i = 0; i < a.length; i += 4) if (Math.abs(a[i] - b[i]) + Math.abs(a[i + 1] - b[i + 1]) + Math.abs(a[i + 2] - b[i + 2]) + Math.abs(a[i + 3] - b[i + 3]) > 40) d++;
    return (fprobes[key] = d > 25);
  };
  const hatHas = name => { const F = F_(); if (Array.isArray(F.hats)) return F.hats.includes(name); return MON.figOptHas('hero', 'hat', name); };
  const glassesHas = () => { const F = F_(); if (Array.isArray(F.glasses)) return F.glasses.includes('reading'); return MON.figOptHas('hero', 'glasses', 'reading'); };
  const propHas = name => { const P = POVk(); return !!(P && P.PROPS && typeof P.PROPS[name] === 'function'); };
  MON.propHas = propHas;
  // does a kit set draw this option? A one-off probe: the set drawn small with and without it (an unknown option changes nothing)
  const probes = {};
  MON.setOptHas = function (name, opt, val, base) {
    const key = name + '|' + opt + '|' + val; if (key in probes) return probes[key];
    const f = SK(name); if (!f) return (probes[key] = false);
    const draw = o => { const cv = FILM.makeCanvas(240, 135); const g = cv.getContext('2d'); g.scale(0.125, 0.125); try { f(g, Object.assign({ t: 0 }, base || {}, o)); } catch (e) { } return g.getImageData(0, 0, 240, 135).data; };
    const a = draw({ [opt]: val }), b = draw({}); let d = 0;
    for (let i = 0; i < a.length; i += 4) if (Math.abs(a[i] - b[i]) + Math.abs(a[i + 1] - b[i + 1]) + Math.abs(a[i + 2] - b[i + 2]) > 30) d++;
    return (probes[key] = d > 40);
  };

  // ================================================================ "you": the hero, with stand-ins for this video's outfits and poses
  // a hero variant (ART.VARIANTS) carrying what the kit cannot draw yet: pyjamas, the graduation cap, reading glasses
  function heroVariant(o) {
    const parts = []; const v = { base: 'hero', extra: {} }; const P = POVk(); const C0 = (P && P.C) || {};
    if (o.outfit === 'pajamas' && !outfitHas('pajamas')) { parts.push('pj'); Object.assign(v.extra, { top: { k: 'buttonshirt', c: '#9CC3E6', sh: '#7EA6CE', under: '#9CC3E6', cuffC: '#9CC3E6' }, bottom: { k: 'trousers', c: '#9CC3E6', sh: '#7EA6CE', cuff: '#9CC3E6', fly: 0 }, shoes: { k: 'flat', c: '#5C6F9C' } }); }
    if (o.hat === 'grad_cap' && !hatHas('grad_cap')) { parts.push('cap'); v.extra.hat = { k: 'mortar', c: C0.gown || '#353A4C', sh: C0.gownSh || '#292D3C', tassel: C0.gold || '#F4BF54' }; }
    if (o.glasses && !glassesHas()) { parts.push('glasses'); v.extra.glasses = 1; }
    if (!parts.length) return null;
    const key = 'you_' + parts.join('_'); if (!ART.VARIANTS[key]) ART.VARIANTS[key] = v;
    stood('you: ' + parts.map(p => ({ pj: "outfit 'pajamas'", cap: "hat 'grad_cap'", glasses: "glasses 'reading'" })[p]).join(', ') + ' (stand-in)');
    return key;
  }
  // the poses the Characters kit is adding, built from its own until it has them (each steps aside the moment POV.POSES has it)
  const STAND = (P, o) => P.POSES.stand(o);
  const POSE_SI = {
    // Monday you's hero pose: one fist on the hip, the other to the sky, the chin up
    strike: (P, o) => Object.assign(P.POSES.akimbo ? P.POSES.akimbo(o) : STAND(P, o), { head: { tilt: -0.1 }, armR: { a: 2.75, e: 0.12, hand: 'fist', flip: 1 } }),
    // leaping out of bed: both arms flung up, one knee up (the caller lifts the figure)
    spring: (P, o) => Object.assign(STAND(P, o), { head: { tilt: -0.12 }, armR: { a: 2.55, e: 0.35, hand: 'open', flip: 1 }, armL: { a: -2.55, e: -0.35, hand: 'open', flip: -1 }, legL: { a: -0.05, k: 0.05 }, legR: { a: 0.75, k: 1.3 } }),
    // braced for a blast: forearms crossed in front of the face, knees bent, head sunk
    brace: (P, o) => Object.assign(STAND(P, o), { lean: 0.04, head: { sink: 14, tilt: 0.06 }, armR: { ik: [46, -352], bend: -1, ul: 0.9, fl: 0.92, hand: 'fist', flip: -1, hrot: 0.6 }, armL: { ik: [6, -318], bend: 1, ul: 0.9, fl: 0.92, hand: 'fist', flip: 1, hrot: -0.6 }, legL: { a: -0.14, k: 0.28 }, legR: { a: 0.14, k: 0.28 } }),
    // drawing on a whiteboard: the marker hand up and forward, the other hand relaxed
    whiteboard: (P, o) => Object.assign(STAND(P, o), { head: { tilt: -0.06, turn: 0.4 }, armR: { a: 2.15 + 0.12 * Math.sin((o.t || 0) * 7), e: 0.55, hand: 'fist', flip: 1 } }),
    // a hand out to touch the gate
    touch_gate: (P, o) => Object.assign(STAND(P, o), { lean: 0.05, armR: { a: 1.3, e: 0.12, hand: 'open', flip: 1, hrot: -0.3 } }),
    // juggling: both hands up at chest height, palms up, bobbing in turn
    juggle: (P, o) => { const ph = (o.t || 0) * 6; return Object.assign(STAND(P, o), { head: { tilt: -0.08 }, armR: { a: 0.85 + 0.3 * Math.sin(ph), e: 1.5, hand: 'open', flip: 1, hrot: -1.2 }, armL: { a: -0.85 - 0.3 * Math.sin(ph + Math.PI), e: -1.5, hand: 'open', flip: -1, hrot: 1.2 } }); },
  };
  const NEW_HERO_POSES = new Set(['juggle', 'brace', 'strike', 'spring', 'drink', 'whiteboard', 'touch_gate']);
  const EXPR_SUB = { awkward: 'guilty', frazzled: 'worried', proud_soft: 'proud', determined: 'firm', calm: 'serene', warm: 'sweet' };
  // a holding the kit lacks -> one it has (the prop itself is drawn by MON.fig from the hand)
  const HOLD_SUB = { cereal: { hold: 'spoon', draw: 'cereal' }, marker: { hold: null, draw: 'marker' }, suitcase: { hold: null, draw: 'suitcase' }, notebook_open: { hold: 'book' } };
  function figOpts(who, o) {
    o = Object.assign({}, o || {}); const P = POVk(); if (!P) return o;
    if (o.expr && EXPR_SUB[o.expr] && !MON.povHas('expr', o.expr)) o.expr = EXPR_SUB[o.expr];
    if (typeof o.pose === 'string' && NEW_HERO_POSES.has(o.pose) && !(P.POSES && P.POSES[o.pose])) {
      stood('pose ' + o.pose + ' (stand-in)');
      if (o.pose === 'drink') { o.pose = 'stand'; o.hold = 'lemon_water'; o.sip = o.sip == null ? 1 : o.sip; }
      else { const f = POSE_SI[o.pose]; o.pose = oo => f(P, oo); }
    }
    if (o.hold && HOLD_SUB[o.hold] && !MON.povHas('holding', o.hold)) { const sub = HOLD_SUB[o.hold]; stood('holding ' + o.hold + ' (stand-in)'); o._draw = sub.draw; o.hold = sub.hold; }
    return o;
  }
  // c.fig with the stand-ins, then any held prop the kit cannot draw yet
  function figDraw(c, who, o) {
    const draw = o._draw; delete o._draw; const f = c.fig(who, o);
    if (draw && f.A) { const h = f.A.handR, s = (o.s || 1); const g = c.g;
      if (draw === 'cereal') { MON.prop(g, 'cereal', h[0] + 10 * s * (o.face || 1), h[1] + 60 * s, 0.9 * s, { t: c.t }); }
      else if (draw === 'marker') MON.prop(g, 'marker', h[0], h[1], 0.9 * s, { a: -0.6 * (o.face || 1) });
      else if (draw === 'suitcase') MON.prop(g, 'suitcase', h[0], h[1] - 10 * s, 0.85 * s, {}); }
    return f;
  }
  MON.you = function (c, o) {
    o = Object.assign({}, o || {}); const key = POVk() ? heroVariant(o) : null;
    let who = 'you'; if (key) { who = key; delete o.outfit; delete o.hat; delete o.glasses; }
    else if (o.glasses === true) o.glasses = 'reading';
    return figDraw(c, who, figOpts(who, o));
  };
  MON.fig = function (c, who, o) {
    if (who === 'you') return MON.you(c, o);
    if (who === 'monday_you') return MON.monday(c, o);
    if (who === 'brain') return MON.brain(c, o);
    if (who === 'fear') return MON.fear(c, o);
    return figDraw(c, who, figOpts(who, o));
  };
  // you on the living-room sofa (the mess around you), the coffee table drawn after
  MON.sofa = function (c, so, fo) {
    so = Object.assign({ tod: 'evening' }, so || {}); MON.living(c, so);
    const a = c.anchor('living', (fo && fo.seatName) || 'sofa_seat_r');
    const f = MON.you(c, Object.assign({ x: a.x, y: 990, s: a.s, seatAt: { x: a.x, y: a.y }, face: 1, pose: 'sit_sofa', expr: 'neutral', tint: ART.tintFor(c, 'living') }, fo || {}));
    if (!(fo && fo.noFront)) MON.livingFront(c, so);
    return f;
  };
  MON.head = f => ART.head(null, f);

  // ================================================================ Monday you
  // the gold rim light behind him, the glint on his head, the headband: the stand-ins while the kit lacks 'monday_you' (or the option)
  MON.glint = function (g, x, y, s, t, k) {
    if (k != null && k <= 0) return; s = s || 1; const tw = 0.75 + 0.25 * Math.sin((t || 0) * 5), a = k == null ? 1 : clamp(k, 0, 1);
    g.save(); g.translate(x, y); g.scale(s * tw, s * tw); g.rotate((t || 0) * 0.6); g.globalAlpha *= a;
    g.beginPath(); for (let i = 0; i < 8; i++) { const r = i % 2 ? 10 : 46, an = i * Math.PI / 4; g.lineTo(Math.cos(an) * r, Math.sin(an) * r); } g.closePath(); g.fillStyle = '#FFFFFF'; g.fill(); g.lineWidth = 3; g.strokeStyle = 'rgba(28,28,28,0.5)'; g.stroke();
    g.restore();
  };
  function rimGlow(g, x, y, s, k) {
    if (k <= 0) return; g.save(); g.globalCompositeOperation = 'screen';
    const cy = y - 400 * s, gr = g.createRadialGradient(x, cy, 60 * s, x, cy, 560 * s); gr.addColorStop(0, C.goldLight + (0.75 * k).toFixed(3) + ')'); gr.addColorStop(0.55, C.goldLight + (0.3 * k).toFixed(3) + ')'); gr.addColorStop(1, C.goldLight + '0)');
    g.fillStyle = gr; g.fillRect(x - 600 * s, cy - 600 * s, 1200 * s, 1200 * s); g.restore();
  }
  function headband(g, A, face) {
    const [hx, hy] = A.head, r = A.headR; g.save(); ell(g, hx, hy, r * 1.01, r * 1.01); g.clip();
    g.beginPath(); g.moveTo(hx - r * 1.1, hy - r * 0.42); g.quadraticCurveTo(hx, hy - r * 0.62, hx + r * 1.1, hy - r * 0.42); g.lineTo(hx + r * 1.1, hy - r * 0.18); g.quadraticCurveTo(hx, hy - r * 0.38, hx - r * 1.1, hy - r * 0.18); g.closePath(); inked(g, '#FFFFFF', 4);
    g.beginPath(); g.moveTo(hx - r * 1.1, hy - r * 0.32); g.quadraticCurveTo(hx, hy - r * 0.52, hx + r * 1.1, hy - r * 0.32); g.lineWidth = 7; g.strokeStyle = C.gold; g.stroke(); g.restore();
    ell(g, hx, hy, r, r); g.lineWidth = 5; g.strokeStyle = INK; g.stroke();
    // the knot's tails at the back of the head
    const bx = hx - face * r * 0.98, by = hy - r * 0.34; g.save(); g.lineJoin = 'round';
    for (const d of [0, 1]) { g.beginPath(); g.moveTo(bx, by); g.lineTo(bx - face * (34 + d * 10), by + 26 + d * 20); g.lineTo(bx - face * (14 + d * 8), by + 34 + d * 18); g.closePath(); inked(g, '#FFFFFF', 3.5); }
    g.restore();
  }
  // the dotted IMAGINARY outline: the figure's silhouette ringed and masked to dots, the figure itself faded to a pale ghost
  let dotPat = null; const scratch = [];
  function scr(i, g) { const w = g.canvas ? g.canvas.width : W, h = g.canvas ? g.canvas.height : H; let cv = scratch[i]; if (!cv || cv.width !== w || cv.height !== h) cv = scratch[i] = FILM.makeCanvas(w, h); const q = cv.getContext('2d'); q.setTransform(1, 0, 0, 1, 0, 0); q.globalCompositeOperation = 'source-over'; q.globalAlpha = 1; q.clearRect(0, 0, w, h); return { cv, q }; }
  function dottedDraw(c, k, drawFig) {
    const g = c.g; const A = scr(0, g), B = scr(1, g);
    A.q.setTransform(g.getTransform()); const c2 = Object.assign({}, c, { g: A.q }); c2.fig = (w, o) => ART.fig(c2, w, o || {});
    const f = drawFig(c2);
    A.q.setTransform(1, 0, 0, 1, 0, 0);
    // the ghost: the figure washed pale
    const ghostA = lerp(1, 0.25, k);
    // the ring: the silhouette spread by 7 px in 16 directions, minus the silhouette itself
    const S = scr(2, g); S.q.drawImage(A.cv, 0, 0); S.q.globalCompositeOperation = 'source-in'; S.q.fillStyle = '#5B4A86'; S.q.fillRect(0, 0, S.cv.width, S.cv.height);
    for (let i = 0; i < 16; i++) { const a = i / 16 * TAU; B.q.drawImage(S.cv, Math.cos(a) * 8, Math.sin(a) * 8); }
    B.q.globalCompositeOperation = 'destination-out'; B.q.drawImage(S.cv, 0, 0);
    if (!dotPat) { const p = FILM.makeCanvas(26, 26), pq = p.getContext('2d'); pq.fillStyle = '#000'; pq.beginPath(); pq.arc(13, 13, 7.5, 0, TAU); pq.fill(); dotPat = p; }
    B.q.globalCompositeOperation = 'destination-in'; B.q.fillStyle = B.q.createPattern(dotPat, 'repeat'); B.q.fillRect(0, 0, B.cv.width, B.cv.height);
    g.save(); g.setTransform(1, 0, 0, 1, 0, 0);
    g.globalAlpha *= ghostA; g.drawImage(A.cv, 0, 0);
    g.globalAlpha = k; g.drawImage(B.cv, 0, 0);
    g.restore(); return f;
  }
  // Fear inside the tracksuit: the zip opens down the chest (k 0..1) on a dark lavender gap, Fear peeking out of it
  function unzipDraw(c, f, k, o) {
    if (!f.A || k <= 0) return; const g = c.g, s = o.s || 1, face = o.face || 1;
    const hx = f.A.head[0], hy = f.A.head[1], px = f.A.pelvis[0], py = f.A.pelvis[1];
    const top = [hx + face * 6 * s, hy + f.A.headR * 1.05], bot = [px + face * 4 * s, py - 20 * s]; const len = (bot[1] - top[1]) * ease.outCubic(clamp(k * 1.4, 0, 1));
    const wdt = 130 * s * ease.outCubic(clamp(k * 1.2, 0, 1));
    g.save(); g.beginPath(); g.moveTo(top[0], top[1]); g.quadraticCurveTo(top[0] - wdt, top[1] + len * 0.5, top[0], top[1] + len); g.quadraticCurveTo(top[0] + wdt, top[1] + len * 0.5, top[0], top[1]); g.closePath();
    inked(g, '#3E3358', 4); g.clip();
    if (k > 0.35) MON.fear(c, { x: top[0], y: top[1] + len + 40 * s, s: 0.9 * s, face, pose: k > 0.85 && o.fearWave ? 'wave' : 'stand', tremble: 2, tag: false, look: [0, 0.1] });
    g.restore();
    // the zip pull
    rr(g, top[0] - 9 * s, top[1] + len - 6 * s, 18 * s, 34 * s, 6 * s); inked(g, '#C9CED4', 3);
  }
  MON.monday = function (c, o) {
    o = Object.assign({ face: 1, s: 1 }, o || {}); const t = c.t, g = c.g, kit = castHas('monday_you');
    const glow = o.glow == null ? 1 : clamp(o.glow, 0, 1), dotted = clamp(o.dotted || 0, 0, 1), unzip = clamp(o.unzip || 0, 0, 1);
    const kitGlow = kit && (MON.optHas('glow') || MON.figOptHas('monday_you', 'glow', 1)), kitDot = kit && (MON.optHas('dotted') || MON.figOptHas('monday_you', 'dotted', 1)),
      kitUnzip = kit && (MON.optHas('unzip') || MON.figOptHas('monday_you', 'unzip', 1));
    if (!kit) stood('monday_you (stand-in: the hero in gold, headband, glint, rim light)');
    if (!kitGlow) rimGlow(g, o.x + (o.dx || 0), o.y + (o.dy || 0), o.s, glow * (1 - dotted));
    const fo = Object.assign({}, o); delete fo.glow; delete fo.dotted; delete fo.unzip; delete fo.fearWave;
    if (kitGlow) fo.glow = glow; if (kitDot) fo.dotted = dotted; if (kitUnzip) fo.unzip = unzip;
    const drawFig = cc => { const f = figDraw(cc, 'monday_you', figOpts('monday_you', Object.assign({}, fo))); if (!kit && f.A) headband(cc.g, f.A, o.face || 1); return f; };
    const f = (dotted > 0 && !kitDot) ? (stood('monday_you dotted (stand-in)'), dottedDraw(c, dotted, drawFig)) : drawFig(c);
    if (unzip > 0 && !kitUnzip) { stood('monday_you unzip (stand-in)'); unzipDraw(c, f, unzip, o); }
    if (!kitGlow && f.A && glow > 0.05 && dotted < 0.5) MON.glint(g, f.A.head[0] + (o.face || 1) * f.A.headR * 0.45, f.A.head[1] - f.A.headR * 0.62, 0.8 * (o.s || 1) * (0.7 + 0.3 * glow), t, glow);
    return f;
  };

  // ================================================================ the brain (stand-in): a small pink brain in a cardigan with a mug
  // (x, y) the feet; s = 1 is 360 px tall (0.45 of the hero). o.pose stand | wave | nod | tuck | arms_wide | sip, o.hold 'mug' | 'sip',
  // o.outfit 'cardigan' | 'bodyguard', o.glasses, o.talk / mouth, o.look, o.blink, o.face. Returns {A: head, headR, mouth, handL, handR}.
  function brainSI(c, o) {
    const g = c.g, t = c.t, s = o.s || 1, face = o.face === -1 ? -1 : 1, guard = o.outfit === 'bodyguard';
    const pose = o.pose || 'stand', sip = o.hold === 'sip' || pose === 'sip';
    const mouth = o.mouth != null ? o.mouth : (o.talk ? FILM.talk(t, o.talk) : 0), blink = o.blink != null ? o.blink : FILM.blink(t, 20);
    const br = FILM.breath(t, 4) * 0.6, nod = (o.nod || 0) + (pose === 'nod' ? 0.6 * Math.max(0, Math.sin(t * 5)) : 0);
    g.save(); g.translate(o.x + (o.dx || 0), o.y + (o.dy || 0)); if (o.tremble) { const tr = FILM.tremble(t, o.tremble, 20); g.translate(tr.dx, tr.dy); }
    g.scale(s * face, s); g.lineJoin = 'round'; g.lineCap = 'round'; const lw = 5 / s;
    if (o.shadow !== false) { ell(g, 0, 0, 90, 14); g.fillStyle = 'rgba(120,60,30,0.18)'; g.fill(); }
    // legs and shoes
    const legC = guard ? '#24252B' : '#8C6A4F';
    for (const sd of [-1, 1]) { rr(g, sd * 30 - 15, -78, 30, 74, 12); inked(g, legC, lw); ell(g, sd * 30 + 12, -6, 26, 13); inked(g, guard ? '#151518' : '#5A4033', lw); }
    // arms (behind the body for the far arm): shoulder at (±62, -168); hand targets per pose
    const sh = [[-60, -170], [60, -170]];
    const wv = Math.sin(t * 9) * 0.5;
    let hands;
    if (pose === 'wave') hands = [[-74, -100], [96 + 14 * wv, -262 - 10 * Math.abs(wv)]];
    else if (pose === 'tuck') hands = [[30, -96], [110, -92]];
    else if (pose === 'arms_wide') hands = [[-150, -205], [150, -205]];
    else if (sip) hands = [[-74, -100], [52, -238]];
    else hands = [[-74, -100], [84, -110]];
    const armC = guard ? '#2A2B31' : '#D8BE96', armSh = guard ? '#1C1D22' : '#C3A67C';
    const arm = (i) => { const [sx, sy] = sh[i], [hx, hy] = hands[i]; const mx = (sx + hx) / 2 + (i ? 14 : -14), my = (sy + hy) / 2 + 12;
      g.beginPath(); g.moveTo(sx, sy); g.quadraticCurveTo(mx, my, hx, hy); g.lineWidth = 30 + 2 * lw; g.strokeStyle = INK; g.stroke(); g.lineWidth = 30; g.strokeStyle = armC; g.stroke();
      ell(g, hx, hy, 17, 17); inked(g, '#F3A3B6', lw); };
    arm(0);
    // the body: a cardigan (oatmeal, buttons, a white shirt) or the bodyguard's black suit and tie
    g.beginPath(); g.moveTo(-70, -200); g.quadraticCurveTo(-82, -110, -66, -70); g.lineTo(66, -70); g.quadraticCurveTo(82, -110, 70, -200); g.quadraticCurveTo(0, -214, -70, -200); g.closePath();
    inked(g, armC, lw); g.save(); g.clip(); g.fillStyle = armSh; g.fillRect(-90, -100, 180, 40); g.restore();
    g.beginPath(); g.moveTo(-22, -204); g.lineTo(0, -150); g.lineTo(22, -204); g.closePath(); inked(g, '#FFFFFF', 3.5 / s);
    if (guard) { g.beginPath(); g.moveTo(-6, -196); g.lineTo(6, -196); g.lineTo(9, -150); g.lineTo(0, -138); g.lineTo(-9, -150); g.closePath(); inked(g, '#1A1A1E', 3 / s); }
    else { line(g, 0, -150, 0, -72, 3.5 / s, INK); for (let i = 0; i < 3; i++) { ell(g, 9, -138 + i * 22, 5, 5); g.fillStyle = '#8C6A4F'; g.fill(); } }
    // the brain (head): a bumpy rounded mass, a middle fissure and folds, pink with one shade
    g.save(); g.translate(0, -210 - br); g.rotate(nod * 0.08);
    const bw = 150, bh = 108;
    const brainPath = () => { g.beginPath(); const n = 11; for (let i = 0; i <= n; i++) { const a = Math.PI + i / n * Math.PI; const r = 1 + 0.07 * Math.sin(i * 2.3); const px = Math.cos(a) * bw * r, py = -bh * 0.55 + Math.sin(a) * bh * r; if (i === 0) g.moveTo(px, py); else { const a0 = Math.PI + (i - 0.5) / n * Math.PI; g.quadraticCurveTo(Math.cos(a0) * bw * 1.16, -bh * 0.55 + Math.sin(a0) * bh * 1.16, px, py); } }
      g.quadraticCurveTo(bw * 1.04, 30, bw * 0.55, 46); g.quadraticCurveTo(0, 62, -bw * 0.55, 46); g.quadraticCurveTo(-bw * 1.04, 30, -bw, -bh * 0.55); g.closePath(); };
    brainPath(); g.fillStyle = C.pink; g.fill(); g.save(); g.clip(); g.fillStyle = C.pinkSh; ell(g, 30, 50, 190, 50); g.fill(); g.restore();
    g.lineWidth = 3.5 / s; g.strokeStyle = C.pinkLine;
    for (const [x0, y0, x1, y1, x2, y2] of [[-110, -120, -70, -96, -96, -60], [-60, -150, -30, -120, -66, -100], [70, -140, 40, -110, 80, -86], [110, -100, 70, -76, 118, -50], [-130, -40, -96, -50, -120, -10]]) { g.beginPath(); g.moveTo(x0, y0); g.quadraticCurveTo(x1, y1, x2, y2); g.stroke(); }
    g.beginPath(); g.moveTo(8, -166); g.quadraticCurveTo(-10, -130, 6, -104); g.stroke();
    brainPath(); g.lineWidth = lw; g.strokeStyle = INK; g.stroke();
    // the face: calm, half-lidded eyes; a small kind smile that opens to talk
    const lk = o.look || [0, 0], ex = 14 * lk[0], ey = 6 * lk[1];
    for (const sd of [-1, 1]) { const x = 30 + sd * 36; if (guard) continue;
      if (blink > 0.5) { g.beginPath(); g.moveTo(x - 14, -4); g.quadraticCurveTo(x, 4, x + 14, -4); g.lineWidth = 4 / s; g.strokeStyle = INK; g.stroke(); continue; }
      ell(g, x + ex * 0.5, -4 + ey, 11, 13); g.fillStyle = INK; g.fill(); ell(g, x + ex * 0.5 - 3, -8 + ey, 3.5, 3.5); g.fillStyle = '#FFFFFF'; g.fill();
      g.save(); ell(g, x + ex * 0.5, -4 + ey, 14, 16); g.clip(); g.fillStyle = C.pink; g.fillRect(x - 20, -26, 40, 20); g.restore();   // the lid half down
      line(g, x - 15, -8, x + 15, -8, 4 / s, INK); }
    if (guard) { rr(g, -22, -24, 104, 34, 14); inked(g, '#17181C', lw); line(g, -22, -14, -40, -20, 4 / s); g.fillStyle = 'rgba(255,255,255,0.5)'; ell(g, 2, -14, 10, 4); g.fill();
      // the earpiece: a coil down from behind
      g.beginPath(); g.moveTo(-120, -10); for (let i = 0; i < 6; i++) g.quadraticCurveTo(-130 + (i % 2) * 14, 8 + i * 12, -124, 14 + i * 12); g.lineWidth = 3 / s; g.strokeStyle = '#E8E8E8'; g.stroke(); ell(g, -118, -14, 8, 8); inked(g, '#E8E8E8', 2.5 / s); }
    if (o.glasses && !guard) { for (const sd of [-1, 1]) { ell(g, 30 + sd * 36, -4, 22, 20); g.lineWidth = 4.5 / s; g.strokeStyle = INK; g.stroke(); } line(g, 8, -6, 52 - 44, -6, 4 / s); line(g, 52 - 8 + 2, -6, 52 + 2, -6, 4 / s); }
    const mo = clamp(mouth, 0, 1);
    if (mo > 0.08) { ell(g, 32, 26, 14, 4 + 12 * mo); inked(g, '#7A2E3A', 3.5 / s); }
    else { g.beginPath(); g.moveTo(16, 22); g.quadraticCurveTo(32, 32, 48, 22); g.lineWidth = 4 / s; g.strokeStyle = INK; g.stroke(); }
    ell(g, -6, 16, 12, 7); g.fillStyle = 'rgba(230,110,140,0.35)'; g.fill(); ell(g, 70, 16, 12, 7); g.fill();
    g.restore();
    arm(1);
    // the mug in the near hand (tea, a wisp of steam), unless the hands are busy
    const hold = o.hold === undefined ? (guard || pose === 'tuck' || pose === 'arms_wide' || pose === 'wave' ? null : 'mug') : o.hold;
    if (hold) { const [hx, hy] = hands[1]; g.save(); g.translate(hx + 6, hy - 8); if (sip) g.rotate(-0.5);
      rr(g, -22, -30, 44, 50, 8); inked(g, C.teal, lw); g.beginPath(); g.arc(24, -6, 13, -1.2, 1.2); g.lineWidth = 8; g.strokeStyle = INK; g.stroke(); g.lineWidth = 3; g.strokeStyle = C.teal; g.stroke();
      g.globalAlpha = 0.6; for (let i = 0; i < 2; i++) { const u = (t * 0.6 + i * 0.5) % 1; g.beginPath(); g.moveTo(-6 + i * 12, -36 - u * 40); g.quadraticCurveTo(-14 + i * 12, -50 - u * 40, -4 + i * 12, -64 - u * 40); g.lineWidth = 4; g.strokeStyle = '#FFFFFF'; g.stroke(); } g.restore(); }
    g.restore();
    const X = (px, py) => [o.x + (o.dx || 0) + px * s * face, o.y + (o.dy || 0) + py * s];
    const A = { head: X(10, -270), headR: 150 * s, headTop: X(0, -380), mouth: X(32, -184), handL: X(...hands[0]), handR: X(...hands[1]), pelvis: X(0, -80) };
    if (o.tag !== false) nameTag(g, 'BRAIN (stand-in)', o.x, o.y + 30 * s, s);
    return Object.assign({}, o, { A });
  }
  function nameTag(g, label, x, y, s) {
    const sz = Math.round(20 * Math.min(1.3, Math.max(0.8, s))); g.save(); g.font = `800 ${sz}px ${FONT}`; const w = g.measureText(label).width + sz;
    g.globalAlpha *= 0.75; rr(g, x - w / 2, y - sz * 0.7, w, sz * 1.4, sz * 0.7); g.fillStyle = '#FFF4E3'; g.fill(); g.lineWidth = 2; g.strokeStyle = INK; g.stroke();
    g.fillStyle = INK; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(label, x, y + 1); g.restore();
  }
  MON.brain = function (c, o) {
    o = Object.assign({ face: 1, s: 1 }, o || {});
    if (castHas('brain')) {
      const fo = Object.assign({}, o); if (fo.glasses === true) fo.glasses = 'reading'; if (fo.hold === undefined && !fo.pose) fo.hold = 'mug';
      return c.fig('brain', fo);
    }
    stood('brain (stand-in)'); return brainSI(c, o);
  };
  // ================================================================ Fear (stand-in): a small, nervous lavender creature, shy and sweet
  function fearSI(c, o) {
    const g = c.g, t = c.t, s = o.s || 1, face = o.face === -1 ? -1 : 1, blink = o.blink != null ? o.blink : FILM.blink(t, 21);
    const tr = FILM.tremble(t, o.tremble == null ? 2 : o.tremble, 21);
    g.save(); g.translate(o.x + (o.dx || 0) + tr.dx, o.y + (o.dy || 0) + tr.dy); g.scale(s * face, s); g.lineJoin = 'round'; g.lineCap = 'round'; const lw = 5 / s;
    if (o.shadow !== false) { ell(g, 0, 0, 70, 11); g.fillStyle = 'rgba(80,50,120,0.18)'; g.fill(); }
    for (const sd of [-1, 1]) { ell(g, sd * 28, -8, 22, 12); inked(g, C.lavSh, lw); }
    const wv = Math.sin(t * 10);
    const armTo = (sd, hx, hy) => { g.beginPath(); g.moveTo(sd * 62, -96); g.quadraticCurveTo(sd * 80, (hy - 96) / 2 - 60, hx, hy); g.lineWidth = 18 + 2 * lw; g.strokeStyle = INK; g.stroke(); g.lineWidth = 18; g.strokeStyle = C.lav; g.stroke(); ell(g, hx, hy, 12, 12); inked(g, C.lav, lw); };
    armTo(-1, -78, -60);
    g.beginPath(); g.moveTo(0, -236); g.bezierCurveTo(70, -236, 92, -150, 86, -80); g.quadraticCurveTo(80, -14, 0, -12); g.quadraticCurveTo(-80, -14, -86, -80); g.bezierCurveTo(-92, -150, -70, -236, 0, -236); g.closePath();
    g.fillStyle = C.lav; g.fill(); g.save(); g.clip(); g.fillStyle = C.lavSh; ell(g, 30, -20, 110, 40); g.fill(); g.restore(); g.lineWidth = lw; g.strokeStyle = INK; g.stroke();
    // a little tuft
    g.beginPath(); g.moveTo(-6, -234); g.quadraticCurveTo(-2, -262, 14, -270); g.moveTo(4, -234); g.quadraticCurveTo(14, -254, 28, -256); g.lineWidth = 4 / s; g.strokeStyle = INK; g.stroke();
    const lk = o.look || [0, 0];
    for (const sd of [-1, 1]) { const x = 14 + sd * 30;
      ell(g, x, -150, 22, 26); inked(g, '#FFFFFF', 4 / s);
      if (blink > 0.5) { line(g, x - 14, -150, x + 14, -150, 4 / s); } else { ell(g, x + 6 * lk[0], -146 + 6 * lk[1], 11, 13); g.fillStyle = INK; g.fill(); ell(g, x + 6 * lk[0] - 3, -151 + 6 * lk[1], 4, 4); g.fillStyle = '#FFFFFF'; g.fill(); }
      g.beginPath(); g.moveTo(x - 16, -186 + sd * 4); g.lineTo(x + 14, -186 - sd * 6); g.lineWidth = 4.5 / s; g.strokeStyle = INK; g.stroke(); }
    // the wobbly worried mouth
    g.beginPath(); g.moveTo(-6, -104); for (let i = 1; i <= 4; i++) g.lineTo(-6 + i * 10, -104 + (i % 2 ? -5 : 2)); g.lineWidth = 4 / s; g.strokeStyle = INK; g.stroke();
    ell(g, -26, -114, 10, 6); g.fillStyle = 'rgba(240,120,170,0.4)'; g.fill(); ell(g, 56, -114, 10, 6); g.fill();
    if (o.pose === 'wave') armTo(1, 96 + 10 * wv, -200 - 8 * Math.abs(wv)); else armTo(1, 76, -58);
    // a bead of sweat
    const sw = (t * 0.5) % 1; g.save(); g.globalAlpha = 1 - sw; ell(g, -66, -196 + sw * 40, 7, 10); inked(g, '#BFE8FF', 3 / s); g.restore();
    g.restore();
    const X = (px, py) => [o.x + px * s * face, o.y + py * s];
    if (o.tag !== false) nameTag(g, 'FEAR (stand-in)', o.x, o.y + 28 * s, s);
    return Object.assign({}, o, { A: { head: X(10, -150), headR: 90 * s, headTop: X(0, -236), mouth: X(14, -104), handL: X(-78, -60), handR: X(96, -200), pelvis: X(0, -60) } });
  }
  MON.fear = function (c, o) {
    o = Object.assign({ face: 1, s: 1 }, o || {});
    if (castHas('fear')) return c.fig('fear', o);
    stood('fear (stand-in)'); return fearSI(c, o);
  };

  // ================================================================ props
  MON.prop = function (g, name, x, y, s, o) {
    o = Object.assign({}, o || {}); s = s || 1; const P = POVk();
    if (P && P.PROPS && typeof P.PROPS[name] === 'function') { try { g.save(); const r = P.PROPS[name](g, x, y, Object.assign({ s, scale: s }, o)); g.restore(); return r; } catch (e) { g.restore(); FILM.warn('POV.PROPS.' + name + ': ' + e.message); } }
    if (!PROP[name]) return null; stood('prop ' + name + ' (stand-in)');
    g.save(); g.translate(x, y); g.scale(s, s); if (o.a) g.rotate(o.a); g.lineJoin = 'round'; g.lineCap = 'round'; const r = PROP[name](g, o); g.restore(); return r;
  };
  const PROP = MON.PROP = {};
  // the alarm clock with a face: (0, 0) its feet's middle; o.time '5:00', o.ring 0..1 (the hammer rattles, the bells shake), o.face, o.look
  PROP.alarmClock = function (g, o) {
    const t = o.t || 0, ring = clamp(o.ring || 0, 0, 1), jit = ring ? Math.sin(t * 80) * 6 * ring : 0, lw = 5;
    g.save(); g.translate(jit, -Math.abs(Math.sin(t * 40)) * 6 * ring); g.rotate(jit * 0.01);
    for (const sd of [-1, 1]) { line(g, sd * 40, -20, sd * 64, 4, 9, INK); line(g, sd * 40, -20, sd * 64, 4, 4, '#C9CED4'); }
    for (const sd of [-1, 1]) { g.save(); g.translate(sd * 70, -176); g.rotate(sd * 0.5 + (ring ? Math.sin(t * 60 + sd) * 0.15 : 0)); g.beginPath(); g.arc(0, 0, 40, Math.PI, 0); g.closePath(); inked(g, '#E5534B', lw); g.restore(); }
    line(g, 0, -190, 0, -214, 6); ell(g, 0, -216, 10, 7); inked(g, '#E5534B', 3.5);
    ell(g, 0, -100, 100, 100); inked(g, '#E5534B', lw); ell(g, 0, -100, 80, 80); inked(g, '#FFFDF5', 4);
    const [hh, mm] = String(o.time || '5:00').split(':').map(Number);
    if (o.face === false) { for (let i = 0; i < 12; i++) { const a = i / 12 * TAU; line(g, Math.sin(a) * 66, -100 - Math.cos(a) * 66, Math.sin(a) * 74, -100 - Math.cos(a) * 74, 4); } }
    else { text(g, (hh || 0) + ':' + String(mm || 0).padStart(2, '0'), 0, -150, { size: 34, weight: 900, color: '#B9473F' });
      const lk = o.look || [0, 0];
      for (const sd of [-1, 1]) { const x = sd * 26; ell(g, x, -104, 15, 17); inked(g, '#FFFFFF', 3.5); ell(g, x + 6 * lk[0], -101 + 5 * lk[1], 7, 9); g.fillStyle = INK; g.fill();
        line(g, x - 14, -128 - (o.stare ? sd * 4 : 0), x + 14, -128 + (o.stare ? sd * 4 : 0), 4); }
      if (ring > 0.3) { ell(g, 0, -64, 16, 12); inked(g, '#7A2E3A', 3.5); } else { g.beginPath(); g.moveTo(-14, -66); g.lineTo(14, -66); g.lineWidth = 4; g.strokeStyle = INK; g.stroke(); } }
    // the hands on the face without eyes: drawn above the eyes as a small dial
    if (ring > 0) { g.lineCap = 'round'; for (const sd of [-1, 1]) for (let i = 0; i < 3; i++) { const a = -Math.PI / 2 + sd * (0.8 + i * 0.35); line(g, sd * 120 * Math.cos(Math.abs(a)) * 0 + Math.cos(a) * 128, -170 + Math.sin(a) * 92, Math.cos(a) * 158, -170 + Math.sin(a) * 116, 5, INK); } }
    g.restore();
  };
  // a ring light on its stand: (0, 0) the stand's foot
  PROP.ringLight = function (g, o) {
    for (const a of [-0.5, 0, 0.5]) line(g, 0, -160, Math.sin(a) * 90, 0, 7);
    line(g, 0, -160, 0, -380, 9); line(g, 0, -160, 0, -380, 4, '#C9CED4');
    ell(g, 0, -470, 92, 92); g.lineWidth = 34; g.strokeStyle = INK; g.stroke(); g.lineWidth = 24; g.strokeStyle = '#FFFBEA'; g.stroke();
    if (o.on !== false) { g.save(); g.globalCompositeOperation = 'screen'; const gr = g.createRadialGradient(0, -470, 60, 0, -470, 220); gr.addColorStop(0, 'rgba(255,250,220,0.0)'); gr.addColorStop(0.4, 'rgba(255,250,220,0.5)'); gr.addColorStop(1, 'rgba(255,250,220,0)'); g.fillStyle = gr; g.fillRect(-240, -700, 480, 460); g.restore(); }
  };
  // folded gym clothes: a stack (tee, shorts) with a sweatband; (0, 0) the bottom centre
  PROP.gymClothes = function (g, o) {
    rr(g, -90, -40, 180, 40, 10); inked(g, '#3E6FA6', 4.5); rr(g, -84, -78, 168, 40, 10); inked(g, '#E37F78', 4.5); line(g, -60, -58, 60, -58, 3, 'rgba(28,28,28,0.4)');
    rr(g, -70, -110, 140, 34, 10); inked(g, '#F7F3EA', 4.5); ell(g, 52, -122, 26, 12); inked(g, C.teal, 4);
  };
  // a shoebox: (0, 0) the bottom centre; o.open 0..1 lifts the lid off the trainers inside
  PROP.shoebox = function (g, o) {
    const op = clamp(o.open || 0, 0, 1);
    rr(g, -150, -110, 300, 110, 10); inked(g, '#F0A35E', 5);
    if (op > 0.05) { g.save(); rr(g, -140, -150, 280, 60, 10); g.clip(); PROP.trainers(g, { s: 0.6, y: -102 }); g.restore(); }
    g.save(); g.translate(-150 + 0 * op, -110 - 80 * op); g.rotate(-0.5 * op); rr(g, -8, -30, 316, 36, 10); inked(g, '#E08E48', 5); g.restore();
    text(g, 'RUN', 0, -54, { size: 46, weight: 900, color: '#FFFFFF' });
  };
  // a pair of trainers side by side; (0, 0) between the soles
  PROP.trainers = function (g, o) {
    const s = o.s || 1, y0 = o.y || 0; g.save(); g.translate(0, y0); g.scale(s, s);
    for (const sd of [-1, 1]) { g.save(); g.translate(sd * 80, 0); g.beginPath(); g.moveTo(-70, 0); g.lineTo(-66, -46); g.quadraticCurveTo(-40, -62, -10, -50); g.quadraticCurveTo(30, -40, 70, -22); g.quadraticCurveTo(84, -10, 76, 0); g.closePath(); inked(g, C.teal, 5); rr(g, -74, -10, 154, 16, 8); inked(g, '#FFFFFF', 4); line(g, -30, -44, 10, -30, 3, '#FFFFFF'); g.restore(); }
    if (o.tag) { line(g, 100, -40, 150, -90, 3); rr(g, 140, -120, 60, 40, 6); inked(g, '#FFFFFF', 3); }
    g.restore();
  };
  // a suitcase (held by the handle at (0, 0))
  PROP.suitcase = function (g, o) { rr(g, -22, -6, 44, 20, 8); inked(g, '#3D3F48', 4); rr(g, -110, 12, 220, 170, 18); inked(g, C.gold, 5); line(g, -40, 12, -40, 182, 4, C.goldSh); line(g, 40, 12, 40, 182, 4, C.goldSh); rr(g, -80, 60, 60, 40, 8); inked(g, '#FFFFFF', 3); };
  // a bowl of cereal (0, 0 the bowl's rim centre)
  PROP.cereal = function (g, o) { g.beginPath(); g.moveTo(-70, -6); g.quadraticCurveTo(-64, 56, 0, 58); g.quadraticCurveTo(64, 56, 70, -6); g.closePath(); inked(g, '#F7F3EA', 4.5); ell(g, 0, -6, 70, 14); inked(g, '#FFF8E8', 4); for (let i = 0; i < 7; i++) { ell(g, -46 + i * 15, -8 + (i % 2) * 4, 9, 6); inked(g, '#E6A64B', 2.5); } };
  // a leaf (0, 0 its middle), o.a the angle
  PROP.leaf = function (g, o) { g.beginPath(); g.moveTo(-44, 0); g.quadraticCurveTo(0, -34, 44, 0); g.quadraticCurveTo(0, 34, -44, 0); g.closePath(); inked(g, '#E5933B', 4); line(g, -50, 0, 40, 0, 3); for (const sd of [-1, 1]) for (let i = 0; i < 3; i++) line(g, -24 + i * 22, 0, -10 + i * 22, sd * 14, 2.5); };
  // a cricket on the ground (0, 0), chirping with o.t
  PROP.cricket = function (g, o) {
    const t = o.t || 0, ch = Math.abs(Math.sin(t * 30)) > 0.6 ? 1 : 0;
    for (const [a, b] of [[-20, 30], [0, 34], [20, 30]]) line(g, a, -12, a + 10, 0, 3.5);
    g.beginPath(); g.moveTo(-40, -10); g.quadraticCurveTo(-10, -40, 40, -18); g.quadraticCurveTo(50, -6, 30, -4); g.closePath(); inked(g, '#5E8A3E', 4);
    ell(g, 44, -18, 14, 12); inked(g, '#5E8A3E', 4); ell(g, 48, -22, 3, 3); g.fillStyle = INK; g.fill();
    line(g, 54, -26, 90, -60, 2.5); line(g, 50, -28, 76, -70, 2.5);
    g.beginPath(); g.moveTo(-10, -16); g.lineTo(-44, -50 - ch * 6); g.lineTo(-40, -6); g.lineWidth = 4; g.strokeStyle = INK; g.stroke();
    if (ch) for (let i = 0; i < 2; i++) { g.beginPath(); g.arc(-50, -50, 20 + i * 14, -2.4, -1.6); g.lineWidth = 3.5; g.strokeStyle = INK; g.stroke(); }
  };
  // a marker pen (0, 0 the grip), red cap
  PROP.marker = function (g, o) { rr(g, -12, -70, 24, 110, 8); inked(g, '#FFFFFF', 4); rr(g, -12, 30, 24, 30, 6); inked(g, o.col || C.red, 4); g.beginPath(); g.moveTo(-8, 60); g.lineTo(0, 78); g.lineTo(8, 60); g.closePath(); inked(g, o.col || C.red, 3); };
  // the notebook (open or closed), used where POV.PROPS.notebook is absent
  PROP.notebook = function (g, o) { rr(g, -80, -100, 160, 200, 10); inked(g, o.c || C.teal, 5); rr(g, -60, -70, 120, 40, 6); inked(g, '#FFFFFF', 3); };

  // ================================================================ sets: stand-in rooms (ART.PH_SETS), drawn only while the kit lacks them
  const cacheRoom = (key, fn) => FILM.cache('mon|room|' + key, q => { q.lineJoin = 'round'; q.lineCap = 'round'; fn(q); });
  const box = (q, x, y, w, h, fill, lw, r) => { rr(q, x, y, w, h, r || 0); inked(q, fill, lw == null ? 4 : lw); };
  const softWall = (q, col, light) => { q.fillStyle = col; q.fillRect(0, 0, W, H); q.save(); q.filter = 'blur(40px)'; q.fillStyle = light || 'rgba(255,240,215,0.35)'; ell(q, 960, 380, 700, 360); q.fill(); q.restore(); };
  const A = (x, y, s) => ({ x, y, s: s || 1 });
  // ---- the arrivals hall: a red-carpet hall; the gate in at the right, velvet ropes, the welcome table at the left
  MON.HALL = { item1: A(330, 698), item2: A(450, 698), item3: A(570, 698), item4: A(690, 698), item5: A(810, 698), table: A(570, 698), behindTable: A(1000, 880, 0.92),
    carpetStart: A(1740, 960), carpetEnd: A(120, 960), enter: A(1720, 985, 1), walk: A(1300, 985, 1), center: A(960, 985), left: A(420, 985), right: A(1440, 985), floor: A(960, 985), board: A(960, 330, 1), gate: A(1690, 960) };
  function hallBack(q) {
    softWall(q, '#F2D7B4'); q.fillStyle = '#E8C49B'; q.fillRect(0, 0, W, 64); line(q, 0, 64, W, 64, 4);
    for (let i = 0; i < 6; i++) { const x = 60 + i * 320; box(q, x, 80, 240, 46, '#FFF4DF', 3.5, 10); }   // ceiling lights
    q.fillStyle = '#D9A777'; q.fillRect(0, 880, W, 200); line(q, 0, 880, W, 880, 4);
    for (let i = 0; i < 12; i++) line(q, i * 180 - 80, 1080, i * 180 + 60, 880, 2.5, 'rgba(120,70,40,0.35)');
    // the gate in: an arched doorway at the right, glass beyond
    q.beginPath(); q.moveTo(1560, 880); q.lineTo(1560, 470); q.arc(1690, 470, 130, Math.PI, 0); q.lineTo(1820, 880); q.closePath(); inked(q, '#A8D3D6', 5);
    q.save(); q.clip(); q.fillStyle = 'rgba(255,255,255,0.35)'; q.beginPath(); q.moveTo(1600, 880); q.lineTo(1690, 340); q.lineTo(1740, 340); q.lineTo(1650, 880); q.fill(); q.restore();
    q.beginPath(); q.moveTo(1540, 880); q.lineTo(1540, 470); q.arc(1690, 470, 150, Math.PI, 0); q.lineTo(1840, 880); q.lineWidth = 22; q.strokeStyle = INK; q.stroke(); q.lineWidth = 14; q.strokeStyle = '#E0B07A'; q.stroke();
    // palm pots either side of the gate
    for (const px of [1470, 1890]) { box(q, px - 40, 800, 80, 80, '#C77F4F', 4, 10); for (let i = 0; i < 5; i++) { q.save(); q.translate(px, 800); q.rotate(-1.2 + i * 0.6); ell(q, 0, -70, 22, 70); inked(q, '#6FA05A', 4); q.restore(); } }
    // the welcome table's back legs, and its cloth top (the front skirt is in hallFront)
    box(q, 250, 690, 640, 22, '#FFFFFF', 4, 8);
  }
  function hallRopes(q) {
    // velvet ropes along the back edge of the carpet: brass posts, red ropes sagging between them
    for (let i = 0; i < 5; i++) { const x = 1000 + i * 120; box(q, x - 8, 790, 16, 100, '#E0B04A', 3.5, 6); ell(q, x, 788, 14, 14); inked(q, '#E0B04A', 3.5); ell(q, x, 890, 26, 8); inked(q, '#C8963A', 3); if (i < 4) { q.beginPath(); q.moveTo(x + 8, 806); q.quadraticCurveTo(x + 60, 850, x + 112, 806); q.lineWidth = 16; q.strokeStyle = INK; q.stroke(); q.lineWidth = 9; q.strokeStyle = C.carpet; q.stroke(); } }
  }
  ART.PH_SETS.arrivalsHall = function (c, o) {
    stoodSet('arrivalsHall (stand-in)'); const g = c.g, t = c.t;
    g.drawImage(cacheRoom('hall', hallBack), 0, 0);
    // the red carpet unrolling from the gate toward the front left (o.carpet 0..1); the roll travels with its end
    const k = o.carpet == null ? 1 : clamp(o.carpet, 0, 1), x1 = 1760, x0 = lerp(1760, 80, ease.inOutSine(k));
    if (k > 0.01) { g.beginPath(); g.moveTo(x1 - 40, 900); g.lineTo(x0, 900); g.lineTo(x0 - 40, 1010); g.lineTo(x1 + 40, 1010); g.closePath(); inked(g, C.carpet, 5);
      line(g, x0 + 10, 916, x1 - 30, 916, 4, '#E5B14B'); line(g, x0 - 30, 994, x1 + 30, 994, 4, '#E5B14B');
      if (k < 0.99) { ell(g, x0 - 18, 955, 32, 58); inked(g, C.carpetSh, 5); ell(g, x0 - 18, 955, 12, 24); inked(g, '#7E2622', 3); } }
    g.drawImage(cacheRoom('hallRopes', hallRopes), 0, 0);
    return { anchorsSet: MON.HALL, floorY: 985 };
  };
  ART.PH_FRONTS.arrivalsHall = function (c, o) {
    const g = c.g; g.drawImage(cacheRoom('hallFront', q => {
      // the table's skirt (hides whoever stands behind it from the waist down) and a WELCOME garland
      q.beginPath(); q.moveTo(250, 708); q.lineTo(890, 708); q.lineTo(910, 900); q.lineTo(230, 900); q.closePath(); inked(q, '#3A8594', 5);
      for (let i = 0; i < 7; i++) line(q, 290 + i * 96, 712, 270 + i * 100, 896, 3, '#2F7280');
      q.beginPath(); q.moveTo(250, 712); for (let i = 0; i < 8; i++) q.quadraticCurveTo(290 + i * 80, 760, 330 + i * 80, 712); q.lineWidth = 5; q.strokeStyle = '#E0B04A'; q.stroke();
    }), 0, 0);
    return { anchorsSet: MON.HALL };
  };
  // ---- the museum: a gallery with a glass case on a plinth, a bench, frames on the walls
  MON.MUSEUM = { case: A(960, 728, 0.7), plinth: A(960, 728), bench: A(1500, 812), benchSeat: A(1500, 800), left: A(420, 985), right: A(1480, 985), center: A(960, 985), floor: A(960, 985), caseTop: A(960, 150) };
  function museumBack(q) {
    softWall(q, '#EADFCF', 'rgba(255,250,240,0.5)'); q.fillStyle = '#C79F76'; q.fillRect(0, 900, W, 180); line(q, 0, 900, W, 900, 4);
    q.fillStyle = '#E0D3BF'; q.fillRect(0, 860, W, 40); line(q, 0, 860, W, 860, 3);
    const frame = (x, y, w, h, art) => { box(q, x - 18, y - 18, w + 36, h + 36, '#D9A54A', 5, 6); box(q, x, y, w, h, art[0], 4); q.save(); q.beginPath(); q.rect(x, y, w, h); q.clip(); for (let i = 1; i < art.length; i++) { ell(q, x + w * (0.25 + 0.25 * i) , y + h * (0.3 + 0.2 * (i % 2)), w * 0.22, h * 0.18); inked(q, art[i], 3.5); } q.restore(); };
    frame(150, 230, 300, 380, ['#BFDCE6', '#F2B587', '#3A8594']); frame(1440, 220, 340, 260, ['#F6DDB8', '#E37F78', '#7BAFE1']);
    // the plinth
    box(q, 760, 728, 400, 172, '#F4EDE2', 5); box(q, 740, 712, 440, 26, '#FFFFFF', 4, 6); q.fillStyle = '#E3D8C6'; q.fillRect(763, 850, 394, 48);
    // the bench
    box(q, 1320, 790, 360, 34, '#9A6B45', 4.5, 8); box(q, 1340, 824, 26, 76, '#7E5536', 4); box(q, 1634, 824, 26, 76, '#7E5536', 4);
    // spot lights on the ceiling track
    line(q, 300, 40, 1620, 40, 8); for (const x of [520, 960, 1400]) { box(q, x - 24, 40, 48, 50, '#3D3F48', 4, 8); }
  }
  ART.PH_SETS.museum = function (c, o) {
    stoodSet('museum (stand-in)'); const g = c.g, k = clamp(o.glow || 0, 0, 1);
    g.drawImage(cacheRoom('museum', museumBack), 0, 0);
    // the case's back glass and the warm light inside it (o.glow)
    rr(g, 770, 150, 380, 566, 6); g.fillStyle = 'rgba(200,232,240,0.45)'; g.fill();
    if (k > 0) { g.save(); g.globalCompositeOperation = 'screen'; const gr = g.createRadialGradient(960, 420, 40, 960, 420, 520); gr.addColorStop(0, `rgba(255,220,140,${0.85 * k})`); gr.addColorStop(1, 'rgba(255,220,140,0)'); g.fillStyle = gr; g.fillRect(400, -100, 1120, 1000); g.restore(); }
    return { anchorsSet: MON.MUSEUM, floorY: 985 };
  };
  ART.PH_FRONTS.museum = function (c, o) {
    const g = c.g; g.save();
    rr(g, 770, 150, 380, 566, 6); g.fillStyle = 'rgba(220,240,248,0.18)'; g.fill(); g.lineWidth = 6; g.strokeStyle = INK; g.stroke();
    g.beginPath(); g.moveTo(800, 700); g.lineTo(880, 170); g.lineTo(930, 170); g.lineTo(850, 700); g.closePath(); g.fillStyle = 'rgba(255,255,255,0.35)'; g.fill();
    g.beginPath(); g.moveTo(1060, 700); g.lineTo(1110, 380); g.lineTo(1130, 380); g.lineTo(1080, 700); g.closePath(); g.fill();
    box(g, 760, 130, 400, 26, '#3D3F48', 4, 6);
    // the rope in front
    for (const x of [640, 1280]) { box(g, x - 8, 840, 16, 110, '#E0B04A', 3.5, 6); ell(g, x, 838, 14, 14); inked(g, '#E0B04A', 3.5); }
    g.beginPath(); g.moveTo(648, 856); g.quadraticCurveTo(960, 930, 1272, 856); g.lineWidth = 16; g.strokeStyle = INK; g.stroke(); g.lineWidth = 9; g.strokeStyle = C.carpet; g.stroke();
    g.restore(); return { anchorsSet: MON.MUSEUM };
  };
  // ---- the desk corner at home: a window (evening or night), the desk with a lamp, a chair, the door with the shoes' spot
  MON.DESK = { seat: A(760, 740, 1), sitFeet: A(760, 985, 1), desk: A(760, 640), notebook: A(640, 640), laptop: A(820, 640), lamp: A(1010, 640), door: A(1600, 975, 1), shoes: A(1390, 985), standDesk: A(560, 985, 1), standDoor: A(1300, 985, 1), window: A(300, 330), left: A(420, 985), center: A(960, 985), right: A(1500, 985), floor: A(960, 985) };
  function deskBack(q, night) {
    softWall(q, night ? '#8E86A8' : '#E8C7A2', night ? 'rgba(255,214,150,0.18)' : 'rgba(255,240,215,0.4)'); q.fillStyle = night ? '#6E5F7A' : '#C08A5E'; q.fillRect(0, 900, W, 180); line(q, 0, 900, W, 900, 4);
    box(q, 110, 140, 380, 360, night ? '#2E3566' : '#F6C79A', 5); line(q, 300, 140, 300, 500, 6); line(q, 110, 320, 490, 320, 6);
    if (night) { ell(q, 200, 220, 34, 34); inked(q, '#FFF4C8', 3); for (const [sx, sy] of [[400, 200], [380, 420], [180, 420], [440, 280]]) { ell(q, sx, sy, 5, 5); q.fillStyle = '#FFF4C8'; q.fill(); } }
    else { q.save(); q.beginPath(); q.rect(110, 140, 380, 360); q.clip(); ell(q, 380, 430, 140, 140); q.fillStyle = '#F59B54'; q.fill(); q.restore(); }
    box(q, 90, 490, 420, 26, '#FFF4DF', 4, 6);
    // a shelf with books, a pinboard
    box(q, 640, 220, 420, 22, '#A8723F', 4, 4); [['#E37F78', 60], ['#3A8594', 50], ['#F4BF54', 66], ['#7BAFE1', 44], ['#E5933B', 58]].forEach(([cl, h], i) => box(q, 670 + i * 46, 220 - h, 38, h, cl, 3.5, 3));
    // the door at the right, a doormat
    box(q, 1470, 300, 270, 600, '#A0674A', 5); box(q, 1450, 280, 310, 22, '#C48A62', 4); ell(q, 1700, 620, 14, 14); inked(q, '#E0B04A', 3.5);
    box(q, 1310, 960, 240, 26, '#B65E45', 4, 8);
    // the chair's back (behind the sitter)
    box(q, 680, 520, 160, 230, '#3D5A73', 5, 30);
  }
  ART.PH_SETS.desk = function (c, o) {
    stoodSet('desk (stand-in)'); const night = o.night || o.tod === 'night';
    c.g.drawImage(cacheRoom('desk|' + (night ? 'n' : 'e'), q => deskBack(q, night)), 0, 0);
    if (night) { const g = c.g; g.save(); g.globalCompositeOperation = 'screen'; const gr = g.createRadialGradient(1010, 520, 20, 1010, 520, 520); gr.addColorStop(0, 'rgba(255,210,140,0.55)'); gr.addColorStop(1, 'rgba(255,210,140,0)'); g.fillStyle = gr; g.fillRect(400, 0, 1200, 1080); g.restore(); }
    return { anchorsSet: MON.DESK, floorY: 985, tint: night ? '#C9BEDA' : null };
  };
  ART.PH_FRONTS.desk = function (c, o) {
    const night = o.night || o.tod === 'night';
    c.g.drawImage(cacheRoom('deskFront|' + (night ? 'n' : 'e'), q => {
      box(q, 360, 630, 820, 30, '#C98A55', 5, 6); q.beginPath(); q.moveTo(380, 660); q.lineTo(1160, 660); q.lineTo(1160, 900); q.lineTo(380, 900); q.closePath(); inked(q, '#B9774B', 5);
      box(q, 410, 690, 340, 80, '#C98A55', 4, 6); ell(q, 580, 730, 16, 8); inked(q, '#E0B04A', 3);
      // the lamp
      box(q, 980, 616, 70, 16, '#3D3F48', 4, 6); line(q, 1015, 616, 1040, 520, 7); line(q, 1040, 520, 1000, 470, 7); q.beginPath(); q.moveTo(960, 500); q.lineTo(1030, 440); q.lineTo(1070, 490); q.lineTo(1000, 540); q.closePath(); inked(q, '#F4BF54', 4);
    }), 0, 0);
    return { anchorsSet: MON.DESK };
  };

  // ================================================================ sets with this video's additions
  // ---- the living room: o.mess 0..1 (laundry, takeaway boxes, dishes, cables: the kit's, else the stand-in), the wall calendar slot
  MON.CAL = { x: 1110, y: 330, w: 340, h: 300 };
  MON.living = function (c, o) {
    o = Object.assign({ tod: 'evening' }, o || {}); const mess = clamp(o.mess || 0, 0, 1);
    const kitMess = mess > 0 && MON.setOptHas('living', 'mess', 1, { tod: o.tod });
    const so = Object.assign({}, o); delete so.cal; if (!kitMess) delete so.mess;
    const r = c.set('living', so) || {};
    const an = (r.anchorsSet || r.anchors || {});
    if (mess > 0 && !kitMess) { stoodSet('living mess (stand-in)'); messBack(c.g, mess, c.t); }
    const slot = an.calendar ? { x: an.calendar.x, y: an.calendar.y, w: an.calendar.w || MON.CAL.w, h: an.calendar.h || MON.CAL.h, kit: true } : MON.CAL;
    if (!an.calendar) stoodSet('living calendar slot (stand-in)');
    MON._cal = slot;
    if (o.cal !== false) MON.weekCal(c.g, slot.x, slot.y, slot.w / 340, Object.assign({ t: c.t, frame: !slot.kit }, o.cal || {}));
    return r;
  };
  MON.livingFront = function (c, o) {
    o = Object.assign({ tod: 'evening' }, o || {}); const r = c.setFront('living', o);
    const mess = clamp(o.mess || 0, 0, 1);
    if (mess > 0 && !MON.setOptHas('living', 'mess', 1, { tod: o.tod })) messFront(c.g, mess, c.t);
    return r;
  };
  function laundry(g, x, y, s, cols) {
    g.save(); g.translate(x, y); g.scale(s, s);
    cols.forEach((cl, i) => { const R = FILM.rng('ldy' + i + cl); g.beginPath(); const cx = -60 + i * 40 + R() * 20, cy = -20 - (i % 2) * 24; g.moveTo(cx - 70, cy + 20); g.quadraticCurveTo(cx - 60, cy - 40, cx, cy - 30); g.quadraticCurveTo(cx + 60, cy - 46, cx + 70, cy + 20); g.closePath(); inked(g, cl, 4.5); line(g, cx - 30, cy - 10, cx + 20, cy + 4, 3, 'rgba(28,28,28,0.35)'); });
    g.restore();
  }
  function messBack(g, k, t) {
    g.save(); g.globalAlpha *= k;
    laundry(g, 470, 700, 1.0, ['#7BAFE1', '#FFFFFF', '#E37F78', '#F4BF54']);    // on the left cushion
    laundry(g, 190, 1000, 1.1, ['#5FAF6E', '#FFFFFF', '#7B6BAE']);              // on the floor by the lamp
    // a sock hung over the sofa back
    g.beginPath(); g.moveTo(640, 600); g.lineTo(650, 680); g.quadraticCurveTo(652, 700, 676, 700); g.lineTo(700, 700); g.lineTo(700, 680); g.lineTo(672, 676); g.lineTo(664, 600); g.closePath(); inked(g, '#E37F78', 4);
    g.restore();
  }
  function messFront(g, k, t) {
    g.save(); g.globalAlpha *= k;
    // takeaway boxes and a stack of dishes on the coffee table
    for (const [x, y, a] of [[1010, 828, -0.06], [1110, 832, 0.05]]) { g.save(); g.translate(x, y); g.rotate(a); g.beginPath(); g.moveTo(-46, 0); g.lineTo(-38, -60); g.lineTo(38, -60); g.lineTo(46, 0); g.closePath(); inked(g, '#FFFFFF', 4); line(g, -38, -60, 0, -76, 3); line(g, 38, -60, 0, -76, 3); g.beginPath(); g.arc(0, -70, 16, Math.PI, 0); g.lineWidth = 3; g.strokeStyle = INK; g.stroke(); rr(g, -18, -40, 36, 16, 4); g.fillStyle = C.red; g.fill(); g.restore(); }
    for (let i = 0; i < 4; i++) { ell(g, 1210, 832 - i * 12, 56 - i * 2, 12); inked(g, i % 2 ? '#E9EEF2' : '#FFFFFF', 3.5); }
    ell(g, 1210, 790, 18, 8); g.fillStyle = '#D9A06E'; g.fill(); line(g, 1240, 770, 1262, 742, 4, '#C9CED4');
    // tangled cables across the floor
    g.beginPath(); g.moveTo(560, 1080); const R = FILM.rng('cables'); let x = 560, y = 1040; for (let i = 0; i < 9; i++) { const nx = x + 40 + R() * 40, ny = 1010 + R() * 60; g.bezierCurveTo(x + 60, y - 50, nx - 70, ny + 50, nx, ny); x = nx; y = ny; }
    g.lineWidth = 10; g.strokeStyle = INK; g.stroke(); g.lineWidth = 5; g.strokeStyle = '#3D3F48'; g.stroke();
    rr(g, x - 8, y - 14, 30, 28, 6); inked(g, '#FFFFFF', 3.5);
    g.restore();
  }
  MON.messFront = messFront;
  // the week calendar on the wall: MON..SUN in one row with big dates; o.ring 'TUE' 0..1 (today ringed in teal), o.circle 0..1 (MON
  // circled in red marker, drawn round), o.glow 0..1 (the MON square glowing), o.rays 0..1 (little rays round the circle), o.today
  // (a TODAY pill under a day). (x, y) the centre; s = 1 is 340 x 300.
  const DAYS3 = ['MON', 'TUE', 'WED', 'THU', 'FRI', 'SAT', 'SUN'];
  MON.weekCal = function (g, x, y, s, o) {
    o = o || {}; const t = o.t || 0; g.save(); g.translate(x, y); g.scale(s, s); g.lineJoin = 'round'; g.lineCap = 'round';
    const w = 340, h = 300; if (o.frame !== false) { line(g, 0, -h / 2 - 40, 0, -h / 2 + 4, 4); ell(g, 0, -h / 2 - 40, 7, 7); inked(g, '#C9CED4', 3); }
    rr(g, -w / 2 + 8, -h / 2 + 10, w, h, 14); g.fillStyle = 'rgba(70,32,16,0.2)'; g.fill();
    rr(g, -w / 2, -h / 2, w, h, 14); inked(g, '#FFFFFF', 5); rr(g, -w / 2, -h / 2, w, 70, [14, 14, 0, 0]); inked(g, C.red, 5);
    text(g, 'THIS WEEK', 0, -h / 2 + 36, { size: 34, weight: 900, color: '#FFFFFF', letter: 2 });
    // the next Monday's big square at the left, then the week in two rows (TUE..SUN)
    const cell = (cx, cy, cw, ch, label, num, big) => { rr(g, cx - cw / 2, cy - ch / 2, cw, ch, 8); inked(g, big ? '#FFF6E6' : '#F6F2EA', 3); text(g, label, cx, cy - ch / 2 + 18, { size: big ? 26 : 18, weight: 900, color: C.grey }); text(g, String(num), cx, cy + 12, { size: big ? 62 : 34, weight: 900 }); };
    const mx = -90, my = 40, mw = 130, mh = 170;
    const glow = clamp(o.glow || 0, 0, 1);
    if (glow > 0) { g.save(); g.globalCompositeOperation = 'screen'; const gr = g.createRadialGradient(mx, my, 20, mx, my, 220); gr.addColorStop(0, `rgba(255,230,150,${0.9 * glow})`); gr.addColorStop(1, 'rgba(255,230,150,0)'); g.fillStyle = gr; g.fillRect(mx - 240, my - 240, 480, 480); g.restore(); }
    cell(mx, my, mw, mh, 'MON', 13, true);
    if (glow > 0) { g.save(); g.globalAlpha *= glow; rr(g, mx - mw / 2, my - mh / 2, mw, mh, 8); g.fillStyle = 'rgba(255,236,170,0.55)'; g.fill(); g.restore(); GFX.sparkles(g, mx, my, 120, t, 5, '#FFFFFF'); }
    const days = [['TUE', 7], ['WED', 8], ['THU', 9], ['FRI', 10], ['SAT', 11], ['SUN', 12]];
    days.forEach(([d, n], i) => { const cx = 20 + (i % 3) * 52, cy = -10 + Math.floor(i / 3) * 100; cell(cx + 26, cy, 48, 88, d, n, false); });
    // TUE ringed (today)
    const rk = clamp(o.ring || 0, 0, 1); if (rk > 0) { g.beginPath(); g.ellipse(46, -10, 34, 52, 0, -Math.PI / 2, -Math.PI / 2 + TAU * rk); g.lineWidth = 7; g.strokeStyle = C.teal; g.stroke(); }
    // MON circled in red marker (a hand-drawn loop with an overshoot)
    const ck = clamp(o.circle || 0, 0, 1); if (ck > 0) { g.beginPath(); for (let i = 0; i <= 60 * ck; i++) { const a = -2.2 + i / 60 * TAU * 1.12, r = 1 + 0.06 * Math.sin(i * 0.4); g.lineTo(mx + Math.cos(a) * 86 * r, my + Math.sin(a) * 108 * r); } g.lineWidth = 11; g.strokeStyle = '#D9443B'; g.stroke(); }
    const ry = clamp(o.rays || 0, 0, 1); if (ry > 0) { for (let i = 0; i < 8; i++) { const a = i / 8 * TAU + 0.2, r0 = 128 + 10 * ry, r1 = r0 + 46 * ease.outBack(ry, 2); line(g, mx + Math.cos(a) * r0, my + Math.sin(a) * r0 * 1.15, mx + Math.cos(a) * r1, my + Math.sin(a) * r1 * 1.15, 7, '#F5A454'); } }
    g.restore();
  };
  // ---- your hand with the red marker (screen or world space): (x, y) the marker's tip, a the arm's angle from below
  MON.hand = function (g, x, y, s, o) {
    o = o || {}; s = s || 1; g.save(); g.translate(x, y); g.scale(s, s); g.rotate(o.a || -0.35);
    rr(g, -10, -10, 20, 70, 6); inked(g, C.red, 4); rr(g, -12, 50, 24, 120, 8); inked(g, '#FFFFFF', 4);
    rr(g, -60, 110, 120, 130, 50); inked(g, '#FCEBCB', 5); rr(g, -72, 230, 144, 420, 46); inked(g, C.teal, 5); rr(g, -78, 226, 156, 40, 16); inked(g, '#2F7280', 4);
    g.restore();
  };
  // ---- the bedroom with the alarm clock on the bedside table; MON.bed: you in bed (asleep or staring), the duvet after you
  MON.bedroom = function (c, o) { o = Object.assign({ tod: 'night', phone: false, clock: false }, o || {}); return c.set('bedroom', o); };
  MON.bed = function (c, so, o) {
    so = Object.assign({ tod: 'night', phone: false, clock: false }, so || {}); o = o || {}; const g = c.g; MON.bedroom(c, so);
    const lie = c.anchor('bedroom', 'lie', [880, 672, 0.9]), up = c.anchor('bedroom', 'sitUp', [720, 676, 0.9]);
    if (o.before) o.before();
    let f;
    g.save(); g.beginPath(); g.rect(-2000, -2000, 6000, (o.sit ? up.y : lie.y) + 34 + 2000); g.clip();
    if (o.sit && ART.povHas('sit_up_bed')) f = MON.you(c, Object.assign({ x: up.x, y: up.y, s: up.s || 0.9, face: 1, pose: 'sit_up_bed', shadow: false }, o.fig || {}));
    else f = MON.you(c, Object.assign({ x: lie.x, y: lie.y, s: lie.s || 0.9, face: -1, pose: 'lie', expr: 'asleep', shadow: false }, o.fig || {}));
    g.restore();
    if (o.mid) o.mid(f);
    c.setFront('bedroom', Object.assign({}, so, o.sit ? { sitUp: true, duvet: o.duvet == null ? 0.55 : o.duvet } : { duvet: o.duvet == null ? 1 : o.duvet, hump: 1 }));
    return f;
  };
  // the alarm clock on the bedside table (the bedroom's phone spot)
  MON.alarm = function (c, o) { const a = c.anchor('bedroom', 'phone', [349, 628, 1]); o = Object.assign({ t: c.t }, o || {}); return MON.prop(c.g, 'alarmClock', o.x || a.x, o.y || a.y + 4, o.s || 0.8, o); };
  // ---- the street with the front gate (the houses street: o.gate true, the kit's anchor; else a stand-in gate drawn over it)
  MON.GATE = { x: 1180, y: 962, s: 1 };
  MON.street = function (c, o) {
    o = Object.assign({}, o || {}); const gk = SK('gate'); const r = c.set('street', Object.assign({ gate: true }, o)) || {};
    const an = r.anchorsSet || r.anchors || {};
    if (an.gate) { MON._gate = an.gate; return r; }
    if (gk) { try { const r2 = gk(c.g, Object.assign({ t: c.t }, o, { x: MON.GATE.x, y: MON.GATE.y })); MON._gate = (r2 && r2.anchorsSet && r2.anchorsSet.gate) || MON.GATE; return r; } catch (e) { FILM.warn('SETS.gate: ' + e.message); } }
    stoodSet('street gate (stand-in)'); MON._gate = Object.assign({}, MON.GATE, o.gateAt || {}); gateSI(c.g, MON._gate.x, MON._gate.y, o.gateOpen || 0);
    return r;
  };
  function gateSI(g, x, y, open) {
    g.save(); g.lineJoin = 'round';
    for (const sd of [-1, 1]) { rr(g, x + sd * 130 - 16, y - 250, 32, 250, 6); inked(g, '#F4EDE2', 5); ell(g, x + sd * 130, y - 254, 22, 14); inked(g, '#F4EDE2', 4); }
    for (let i = 0; i < 4; i++) { const px = x - 340 + i * 60; rr(g, px - 10, y - 150, 20, 150, 4); inked(g, '#FFFFFF', 4); } for (let i = 0; i < 4; i++) { const px = x + 160 + i * 60; rr(g, px - 10, y - 150, 20, 150, 4); inked(g, '#FFFFFF', 4); }
    line(g, x - 360, y - 110, x - 150, y - 110, 8); line(g, x + 150, y - 110, x + 360, y - 110, 8);
    const w = 220 * Math.cos(clamp(open, 0, 1) * 1.2); g.beginPath(); g.moveTo(x - 110, y - 200); g.lineTo(x - 110 + w, y - 200); g.lineTo(x - 110 + w, y - 20); g.lineTo(x - 110, y - 20); g.closePath(); inked(g, '#3A8594', 5);
    for (let i = 1; i < 5; i++) line(g, x - 110 + w * i / 5, y - 200, x - 110 + w * i / 5, y - 20, 4);
    ell(g, x - 110 + w - 18, y - 110, 9, 9); inked(g, '#E0B04A', 3);
    g.restore();
  }
  MON.gate = () => MON._gate || MON.GATE;

  // ================================================================ cards: the kit's, else the stand-ins (drawn in the current transform)
  MON.card = function (c, name, o) { return MON.raw(c.g, name, Object.assign({}, o || {}), c.t); };
  MON.raw = function (g, name, o, time) {
    const f = SK(name); g.save(); let r = null, done = false;
    if (f && !o.standIn) { try { const ko = Object.assign({}, o, { time: o.time == null ? time : o.time }); r = f(g, ko) || null; done = true; } catch (e) { FILM.warn('SETS.' + name + ': ' + e.message); } }
    if (!done && F[name]) { stoodSet('card ' + name + ' (stand-in)'); try { r = F[name](g, Object.assign({ time }, o)) || null; } catch (e) { FILM.warn('MON.F.' + name + ': ' + e.message); } }
    else if (!done) { try { r = MUM.raw(g, name, o, time); } catch (e) { } }
    g.restore(); return r;
  };
  MON.has = name => !!SK(name);
  const F = MON.F = {};
  // the stand-ins' entrance: k 0..1 pops in (from 35%, overshoot), 1..2 lifts out and fades
  function enter(g, o) {
    const k = o.k == null ? 1 : o.k; if (k <= 0 || k >= 2) return false;
    const kin = clamp(k, 0, 1), kout = clamp(k - 1, 0, 1), e = kin >= 1 ? 1 : 0.35 + 0.65 * ease.outBack(kin, 1.8);
    g.translate(o.x == null ? 960 : o.x, (o.y == null ? 540 : o.y) - 50 * kout); if (o.rot) g.rotate(o.rot);
    const s = (o.scale || 1) * e; g.scale(s, s); g.globalAlpha *= clamp(kin * 4, 0, 1) * (1 - kout); g.lineJoin = 'round'; g.lineCap = 'round'; return true;
  }
  const paper = (g, w, h, o) => { o = o || {}; rr(g, -w / 2 + 12, -h / 2 + 16, w, h, 30); g.fillStyle = 'rgba(70,32,16,0.22)'; g.fill(); rr(g, -w / 2, -h / 2, w, h, 30); inked(g, o.fill || C.paper, LW() + 1);
    if (o.band) { g.save(); rr(g, -w / 2, -h / 2, w, h, 30); g.clip(); g.fillStyle = o.band; g.fillRect(-w / 2, -h / 2, w, o.bandH || 110); g.restore(); line(g, -w / 2, -h / 2 + (o.bandH || 110), w / 2, -h / 2 + (o.bandH || 110), 4); rr(g, -w / 2, -h / 2, w, h, 30); inked(g, null, LW() + 1); if (o.title) text(g, o.title, 0, -h / 2 + (o.bandH || 110) / 2 + 2, { size: o.titleSize || 64, weight: 900, color: '#FFFFFF', letter: 3 }); } };
  const tick = (g, x, y, s, col) => { g.save(); g.translate(x, y); g.scale(s, s); g.beginPath(); g.moveTo(-22, 2); g.lineTo(-6, 18); g.lineTo(24, -16); g.lineWidth = 11; g.strokeStyle = col || '#FFFFFF'; g.lineCap = 'round'; g.lineJoin = 'round'; g.stroke(); g.restore(); };
  const strike = (g, x0, x1, y, k, w) => { if (k <= 0) return; const xe = x0 + (x1 - x0) * ease.outCubic(clamp(k, 0, 1)); line(g, x0, y, xe, y - 6, (w || 12) + 6, INK); line(g, x0, y, xe, y - 6, w || 12, C.red); };
  MON.tick = tick; MON.strike = strike;
  // ---- the 10:00 timer: a stopwatch, the time counting down (o.secs left, 600 = 10:00), o.done 0..1 (0:00 with a teal tick)
  F.timer = function (g, o) {
    if (!enter(g, o)) return; const secs = Math.max(0, o.secs == null ? 600 : o.secs), done = clamp(o.done || 0, 0, 1), r = 230;
    rr(g, -36, -r - 70, 72, 50, 12); inked(g, '#3D3F48', 5); line(g, r * 0.7, -r * 0.7, r * 0.86, -r * 0.86, 22); line(g, r * 0.7, -r * 0.7, r * 0.86, -r * 0.86, 12, '#3D3F48');
    ell(g, 10, 14, r, r); g.fillStyle = 'rgba(70,32,16,0.22)'; g.fill(); ell(g, 0, 0, r, r); inked(g, done > 0.5 ? C.teal : '#E5933B', LW() + 2); ell(g, 0, 0, r - 30, r - 30); inked(g, '#FFFDF5', 4);
    const frac = secs / 600; g.beginPath(); g.arc(0, 0, r - 46, -Math.PI / 2, -Math.PI / 2 + TAU * frac); g.lineWidth = 20; g.strokeStyle = done > 0.5 ? C.teal : '#F5A454'; g.lineCap = 'round'; g.stroke();
    const mm = Math.floor(secs / 60), ss = Math.floor(secs % 60);
    text(g, mm + ':' + String(ss).padStart(2, '0'), 0, done > 0.5 ? -24 : 6, { size: 120, weight: 900, color: done > 0.5 ? C.teal : INK });
    if (done > 0) { g.save(); g.globalAlpha *= done; ell(g, 0, 92, 46, 46); inked(g, C.teal, 5); tick(g, 0, 92, 1.3); g.restore(); }
    return { r };
  };
  // ---- the inbox: an envelope, INBOX, the unread count (o.n) running down to 0 (a tick at 0)
  F.inbox = function (g, o) {
    if (!enter(g, o)) return; const n = Math.max(0, Math.round(o.n == null ? 99 : o.n)), w = 620, h = 420;
    paper(g, w, h, { band: '#7BAFE1', title: 'INBOX', bandH: 120 });
    g.save(); g.translate(-150, 70); rr(g, -110, -70, 220, 140, 14); inked(g, '#FFFFFF', 5); g.beginPath(); g.moveTo(-110, -64); g.lineTo(0, 16); g.lineTo(110, -64); g.lineWidth = 5; g.strokeStyle = INK; g.stroke(); g.restore();
    ell(g, 140, 70, 100, 100); inked(g, n ? C.red : C.teal, LW() + 1);
    if (n) text(g, String(n), 140, 76, { size: n > 99 ? 72 : 96, weight: 900, color: '#FFFFFF' }); else tick(g, 140, 70, 2.2);
  };
  // ---- the plinth plate: LEGEND on brass
  F.legend = function (g, o) {
    if (!enter(g, o)) return; const w = 560, h = 150; rr(g, -w / 2 + 10, -h / 2 + 12, w, h, 18); g.fillStyle = 'rgba(70,32,16,0.25)'; g.fill();
    rr(g, -w / 2, -h / 2, w, h, 18); inked(g, '#D9A54A', LW() + 1); rr(g, -w / 2 + 16, -h / 2 + 16, w - 32, h - 32, 10); g.lineWidth = 3; g.strokeStyle = '#8A6420'; g.stroke();
    for (const sd of [-1, 1]) { ell(g, sd * (w / 2 - 34), 0, 8, 8); g.fillStyle = '#8A6420'; g.fill(); }
    text(g, o.label || 'LEGEND', 0, 4, { size: 84, weight: 900, color: '#4A3410', letter: 8 });
  };
  // ---- the checklist: o.items (5 lines), o.ticked 0..n (fractional: the last tick drawing)
  F.checklist = function (g, o) {
    if (!enter(g, o)) return; const items = o.items || ['NOTEBOOK', 'GYM CLOTHES', '14 DOMAINS', 'RING LIGHT', 'CALENDAR'], tk = o.ticked == null ? 0 : o.ticked, w = 760, rh = 104, h = 150 + items.length * rh;
    paper(g, w, h, { band: C.teal, title: 'READY?', bandH: 120 });
    items.forEach((it, i) => { const y = -h / 2 + 120 + 30 + rh / 2 + i * rh, k = clamp(tk - i, 0, 1);
      rr(g, -w / 2 + 50, y - 34, 68, 68, 12); inked(g, k > 0 ? C.teal : '#FFFFFF', 4.5); if (k > 0) { g.save(); g.translate(-w / 2 + 84, y); const e = ease.outBack(k, 2.4); g.scale(e, e); tick(g, 0, 0, 1.4); g.restore(); }
      text(g, it, -w / 2 + 150, y + 2, { size: 58, weight: 900, align: 'left', color: k > 0.5 ? INK : '#5A5550' }); });
  };
  // ---- a generic video site on a laptop screen: a grid of thumbnails (sunrise, alarm clock, a runner), no logo, no red play button;
  // o.n (videos watched) on a counter pill
  F.videoGrid = function (g, o) {
    if (!enter(g, o)) return; const n = Math.round(o.n == null ? 40 : o.n), t = o.time || 0, w = 1060, h = 660;
    rr(g, -w / 2 - 30, -h / 2 - 30, w + 60, h + 60, 30); inked(g, '#3D3F48', LW() + 1); rr(g, -w / 2, -h / 2, w, h, 12); inked(g, '#F7F3EA', 4);
    g.beginPath(); g.moveTo(-w / 2 - 110, h / 2 + 30); g.lineTo(w / 2 + 110, h / 2 + 30); g.lineTo(w / 2 + 60, h / 2 + 80); g.lineTo(-w / 2 - 60, h / 2 + 80); g.closePath(); inked(g, '#C9CED4', 5);
    rr(g, -w / 2, -h / 2, w, 70, [12, 12, 0, 0]); g.fillStyle = '#E3E8EC'; g.fill(); rr(g, -w / 2 + 160, -h / 2 + 14, w - 320, 42, 21); inked(g, '#FFFFFF', 3); text(g, 'how to wake up at 5', -w / 2 + 190, -h / 2 + 36, { size: 30, weight: 800, align: 'left', color: C.grey });
    const cols = ['#F6C79A', '#BFDCE6', '#F4BF54', '#E8B6C8', '#C9E3B8', '#F2B587'];
    for (let i = 0; i < 6; i++) { const cx = -w / 2 + 60 + (i % 3) * 320, cy = -h / 2 + 110 + Math.floor(i / 3) * 260, tw = 300, th = 170;
      const lit = i < Math.min(6, n); rr(g, cx, cy, tw, th, 10); inked(g, cols[i], 3.5);
      g.save(); rr(g, cx, cy, tw, th, 10); g.clip();
      if (i % 3 === 0) { ell(g, cx + tw / 2, cy + th, 70, 70); g.fillStyle = '#F59B54'; g.fill(); } else if (i % 3 === 1) { ell(g, cx + tw / 2, cy + th / 2, 44, 44); inked(g, '#E5534B', 3); text(g, '5:00', cx + tw / 2, cy + th / 2 + 2, { size: 26, weight: 900, color: '#FFFFFF' }); } else { ell(g, cx + tw / 2, cy + 60, 20, 20); inked(g, '#3A8594', 3); line(g, cx + tw / 2, cy + 80, cx + tw / 2 - 20, cy + 140, 8); line(g, cx + tw / 2, cy + 100, cx + tw / 2 + 30, cy + 90, 7); }
      g.restore(); g.beginPath(); g.moveTo(cx + tw - 58, cy + th - 44); g.lineTo(cx + tw - 30, cy + th - 28); g.lineTo(cx + tw - 58, cy + th - 12); g.closePath(); g.fillStyle = 'rgba(255,255,255,0.9)'; g.fill();
      rr(g, cx, cy + th + 14, tw * 0.8, 16, 8); g.fillStyle = '#D9D2C6'; g.fill(); if (lit) { rr(g, cx, cy + th - 8, tw, 8, 4); g.fillStyle = C.teal; g.fill(); } }
    // the counter pill
    g.save(); g.translate(w / 2 - 40, -h / 2 - 10); rr(g, -150, -60, 300, 120, 60); inked(g, C.teal, LW() + 1); text(g, '▶ ' + n, 0, 4, { size: 76, weight: 900, color: '#FFFFFF' }); g.restore();
  };
  const DOMAINS = ['mondayme.io', 'newmonday.app', 'legendmode.co', 'tenpages.club', 'wakeat5.net', 'bestmonday.org', 'freshstart.io', 'mondayme.app', 'theplan.today', 'new-me.co', 'mondayclub.net', 'readyset.io', 'onemonday.app', 'bigmonday.co'];
  MON.DOMAINS = DOMAINS;
  // ---- a domain card: the address in a browser bar, REGISTERED, the date
  F.domainCard = function (g, o) {
    if (!enter(g, o)) return; const w = 820, h = 330; paper(g, w, h, { band: '#7BAFE1', title: 'YOUR DOMAIN', bandH: 100, titleSize: 56 });
    rr(g, -w / 2 + 40, -30, w - 80, 96, 48); inked(g, '#FFFFFF', 4); ell(g, -w / 2 + 90, 18, 16, 16); inked(g, C.teal, 3); text(g, o.name || 'mondayme.io', -w / 2 + 130, 20, { size: 64, weight: 900, align: 'left' });
    rr(g, -150, 96, 300, 56, 28); inked(g, '#E6F4EA', 3.5); text(g, 'REGISTERED', 0, 125, { size: 44, weight: 900, color: '#3E8A5A' });
  };
  // ---- a shopping cart with a domain card in it (o.items: how many things inside)
  F.cart = function (g, o) {
    if (!enter(g, o)) return; const t = o.time || 0;
    g.save(); g.translate(0, 40); line(g, -330, -260, -260, -260, 12); line(g, -260, -260, -200, 120, 12);
    g.beginPath(); g.moveTo(-240, -170); g.lineTo(300, -170); g.lineTo(250, 80); g.lineTo(-200, 80); g.closePath(); inked(g, '#E3E8EC', LW() + 2);
    for (let i = 1; i < 5; i++) line(g, -230 + i * 100, -170, -200 + i * 90, 80, 4, '#9AA3AA'); for (let i = 1; i < 3; i++) line(g, -230 + i * 8, -170 + i * 83, 290 - i * 16, -170 + i * 83, 4, '#9AA3AA');
    line(g, -200, 120, 250, 120, 10); for (const x of [-170, 220]) { ell(g, x, 160, 34, 34); inked(g, '#3D3F48', 5); }
    g.restore();
    g.save(); g.translate(30, -150); g.rotate(-0.06); F.domainCard(g, { k: 1, scale: 0.62, name: o.name }); g.restore();
  };
  // ---- the app downloading on a phone: a calm generic app icon (a moon over a wave), the bar (o.k 0..1) and the per cent
  F.appDownload = function (g, o) {
    if (!enter(g, o)) return; const k = clamp(o.dl == null ? (o.p == null ? 0.5 : o.p) : o.dl, 0, 1), w = 520, h = 900;
    rr(g, -w / 2 + 12, -h / 2 + 16, w, h, 70); g.fillStyle = 'rgba(70,32,16,0.25)'; g.fill(); rr(g, -w / 2, -h / 2, w, h, 70); inked(g, '#3D3F48', LW() + 1); rr(g, -w / 2 + 22, -h / 2 + 22, w - 44, h - 44, 52); inked(g, '#F3EEF8', 3);
    g.save(); g.translate(0, -140); rr(g, -120, -120, 240, 240, 56); inked(g, '#8E7CC3', 5); ell(g, -20, -30, 50, 50); g.fillStyle = '#FFF4C8'; g.fill(); ell(g, 2, -46, 46, 46); g.fillStyle = '#8E7CC3'; g.fill(); g.beginPath(); g.moveTo(-90, 60); g.quadraticCurveTo(-45, 20, 0, 60); g.quadraticCurveTo(45, 100, 90, 60); g.lineWidth = 9; g.strokeStyle = '#FFFFFF'; g.stroke(); g.restore();
    text(g, 'CALM', 0, 70, { size: 64, weight: 900 });
    rr(g, -190, 170, 380, 44, 22); inked(g, '#FFFFFF', 4); rr(g, -186, 174, 372 * k, 36, 18); g.fillStyle = C.teal; g.fill();
    text(g, Math.round(k * 100) + '%', 0, 280, { size: 64, weight: 900, color: C.teal });
  };
  // ---- a long receipt unrolling down the frame: o.len 0..1, the items with no currency
  F.receiptLong = function (g, o) {
    if (!enter(g, o)) return; const len = clamp(o.len == null ? 1 : o.len, 0, 1), w = 520, full = 1500, h = 160 + (full - 160) * len;
    const items = [['NOTEBOOK', '12.00'], ['GYM CLOTHES', '64.00'], ['RING LIGHT', '39.00'], ['14 DOMAINS', '168.00'], ['RUNNING SHOES', '120.00'], ['CALM APP', '59.99'], ['PLANNER', '24.00'], ['WATER BOTTLE', '18.00'], ['ALARM CLOCK', '22.00'], ['HEADBAND', '9.00'], ['BOOK: 5 AM', '17.00']];
    g.save(); g.beginPath(); g.moveTo(-w / 2, -40); g.lineTo(w / 2, -40); g.lineTo(w / 2, h); for (let i = 0; i <= 13; i++) g.lineTo(w / 2 - i * w / 13, h + (i % 2 ? 18 : 0)); g.closePath(); inked(g, '#FFFFFF', 4.5); g.clip();
    text(g, 'RECEIPT', 0, 30, { size: 64, weight: 900, letter: 6 }); line(g, -w / 2 + 30, 80, w / 2 - 30, 80, 3, '#9AA3AA');
    items.forEach((it, i) => { const y = 140 + i * 116; text(g, it[0], -w / 2 + 34, y, { size: 46, weight: 800, align: 'left', maxW: 300 }); text(g, it[1], w / 2 - 34, y, { size: 46, weight: 800, align: 'right', color: '#5A5550' }); });
    g.restore();
    rr(g, -w / 2 - 40, -80, w + 80, 70, 30); inked(g, '#3D3F48', 5);
  };
  // ---- the progress bar filled with shopping bags: o.k 0..1 (bags fill it), o.label (STARTED 0%)
  F.progressBags = function (g, o) {
    if (!enter(g, o)) return; const k = clamp(o.fill == null ? 1 : o.fill, 0, 1), w = 1300, h = 210;
    text(g, 'PROGRESS', -w / 2, -h / 2 - 70, { size: 64, weight: 900, align: 'left', letter: 3 });
    rr(g, -w / 2 + 10, -h / 2 + 14, w, h, h / 2); g.fillStyle = 'rgba(70,32,16,0.22)'; g.fill(); rr(g, -w / 2, -h / 2, w, h, h / 2); inked(g, '#FFFFFF', LW() + 2);
    g.save(); rr(g, -w / 2, -h / 2, w, h, h / 2); g.clip(); const n = 9;
    for (let i = 0; i < n; i++) { const u = (i + 1) / n; if (u > k + 0.06) break; const bx = -w / 2 + 80 + i * 140, by = 30; g.save(); g.translate(bx, by); g.rotate((i % 2 ? 0.08 : -0.06)); rr(g, -56, -60, 112, 120, 10); inked(g, ['#E37F78', '#F4BF54', '#7BAFE1', '#5FAF6E'][i % 4], 4.5); g.beginPath(); g.arc(0, -60, 26, Math.PI, 0); g.lineWidth = 7; g.strokeStyle = INK; g.stroke(); g.restore(); }
    g.restore(); rr(g, -w / 2, -h / 2, w, h, h / 2); inked(g, null, LW() + 2);
    const lb = o.label || 'STARTED 0%'; g.save(); g.translate(0, h / 2 + 90); g.font = `900 64px ${FONT}`; const lw2 = g.measureText(lb).width + 90; rr(g, -lw2 / 2, -52, lw2, 104, 52); inked(g, C.red, LW()); text(g, lb, 0, 4, { size: 64, weight: 900, color: '#FFFFFF' }); g.restore();
  };
  // ---- the reminder: a bell card; o.when 'MON' | 'NOW', o.strike 0..1 (MON crossed out), o.flip 0..1 (MON flips over to NOW)
  F.reminder = function (g, o) {
    if (!enter(g, o)) return; const t = o.time || 0, w = 760, h = 520;
    paper(g, w, h, { band: '#F5A454', title: 'REMINDER', bandH: 120 });
    g.save(); g.translate(-w / 2 + 150, 70); GFX.bell(g, 0, 0, 1.6, Math.sin(t * 9) * 0.18); g.restore();
    const fl = clamp(o.flip || 0, 0, 1), sx = Math.abs(Math.cos(fl * Math.PI)), word = fl < 0.5 ? 'MON' : 'NOW';
    g.save(); g.translate(110, 76); g.scale(1, Math.max(0.04, sx)); text(g, word, 0, 0, { size: 170, weight: 900, color: word === 'NOW' ? C.red : INK }); g.restore();
    if (fl < 0.5) strike(g, -60, 290, 80, clamp(o.strike || 0, 0, 1), 18);
  };
  // ---- the pause sign (the series' round pause)
  F.pauseIcon = function (g, o) { if (!enter(g, o)) return; ell(g, 10, 14, 200, 200); g.fillStyle = 'rgba(0,0,0,0.2)'; g.fill(); ell(g, 0, 0, 200, 200); inked(g, 'rgba(255,255,255,0.96)', 9); for (const sd of [-1, 1]) { rr(g, sd * 58 - 32, -100, 64, 200, 20); inked(g, INK, 0); } };
  // ---- the judges' score cards on sticks: three 10s; o.turned 0..1 turns them round to face the wall (their blank backs)
  F.scoreCards = function (g, o) {
    if (!enter(g, o)) return; const tn = clamp(o.turned || 0, 0, 1);
    for (let i = 0; i < 3; i++) { const x = (i - 1) * 300, k = clamp(tn * 1.6 - i * 0.3, 0, 1), sx = Math.cos(k * Math.PI), back = sx < 0;
      line(g, x, 80, x, 300, 16); line(g, x, 80, x, 300, 8, '#C98A55');
      g.save(); g.translate(x, -20); g.scale(Math.max(0.04, Math.abs(sx)), 1); rr(g, -110, -130, 220, 220, 18); inked(g, back ? '#E9E2D4' : '#FFFFFF', LW() + 1);
      if (!back) text(g, '10', 0, -16, { size: 130, weight: 900, color: C.teal }); g.restore(); }
  };
  // ---- the huge block WRITE THE BOOK shrinking (o.shrink 0..1) to a small cube: 10 MIN
  F.bigBlock = function (g, o) {
    if (!enter(g, o)) return; const k = ease.inOutCubic(clamp(o.shrink || 0, 0, 1)), s = lerp(1, 0.32, k), d = 90 * s;
    g.save(); g.scale(s, s); const w = 900, h = 560;
    g.beginPath(); g.moveTo(-w / 2, -h / 2); g.lineTo(-w / 2 + 120, -h / 2 - 110); g.lineTo(w / 2 + 120, -h / 2 - 110); g.lineTo(w / 2, -h / 2); g.closePath(); inked(g, '#F7C98B', LW() / s);
    g.beginPath(); g.moveTo(w / 2, -h / 2); g.lineTo(w / 2 + 120, -h / 2 - 110); g.lineTo(w / 2 + 120, h / 2 - 110); g.lineTo(w / 2, h / 2); g.closePath(); inked(g, '#D98E52', LW() / s);
    rr(g, -w / 2, -h / 2, w, h, 6); inked(g, '#F1A95E', LW() / s);
    if (k < 0.6) { g.globalAlpha *= 1 - k / 0.6; text(g, 'WRITE', 0, -110, { size: 150, weight: 900, color: '#FFFFFF', stroke: 10 }); text(g, 'THE BOOK', 0, 80, { size: 150, weight: 900, color: '#FFFFFF', stroke: 10 }); }
    g.restore();
    if (k > 0.55) { const a = clamp((k - 0.55) / 0.3, 0, 1); g.save(); g.globalAlpha *= a; text(g, '10 MIN', 0, 4, { size: 80, weight: 900, color: '#FFFFFF', stroke: 8 }); g.restore(); }
  };
  // ---- a typed line on a page (a laptop's document): o.text, o.type 0..1 (letters typed), a caret
  F.typedLine = function (g, o) {
    if (!enter(g, o)) return; const t = o.time || 0, s = String(o.text || 'It was a Tuesday.'), k = clamp(o.type == null ? 1 : o.type, 0, 1), w = 1200, h = 600;
    rr(g, -w / 2 - 34, -h / 2 - 34, w + 68, h + 68, 32); inked(g, '#3D3F48', LW() + 1); rr(g, -w / 2, -h / 2, w, h, 10); inked(g, '#FFFFFF', 4);
    rr(g, -w / 2, -h / 2, w, 64, [10, 10, 0, 0]); g.fillStyle = '#E3E8EC'; g.fill(); text(g, 'my_book.doc', 0, -h / 2 + 33, { size: 30, weight: 800, color: C.grey });
    text(g, 'CHAPTER 1', -w / 2 + 80, -h / 2 + 150, { size: 52, weight: 900, align: 'left', color: '#9AA3AA', letter: 4 });
    const shown = s.slice(0, Math.round(s.length * k)); g.save(); g.font = `800 84px ${FONT}`; const tw = g.measureText(shown).width; g.restore();
    text(g, shown, -w / 2 + 80, 20, { size: 84, weight: 800, align: 'left' });
    if (Math.floor(t * 2.2) % 2 === 0 || k < 1) rr(g, -w / 2 + 86 + tw, -26, 8, 92, 3), g.fillStyle = C.teal, g.fill();
    for (let i = 0; i < 3; i++) { rr(g, -w / 2 + 80, 120 + i * 50, w - 160 - i * 180, 18, 9); g.fillStyle = '#F1ECE3'; g.fill(); }
  };
  // ---- the HERO badge: a rosette with ribbons
  F.heroBadge = function (g, o) {
    if (!enter(g, o)) return; const t = o.time || 0;
    for (const sd of [-1, 1]) { g.beginPath(); g.moveTo(sd * 20, 60); g.lineTo(sd * 70, 230); g.lineTo(sd * 40, 210); g.lineTo(sd * 20, 240); g.lineTo(sd * -10, 70); g.closePath(); inked(g, sd < 0 ? C.teal : '#2F7280', LW()); }
    g.beginPath(); for (let i = 0; i < 24; i++) { const a = i / 24 * TAU, r = i % 2 ? 130 : 150; g.lineTo(Math.cos(a) * r, Math.sin(a) * r); } g.closePath(); inked(g, '#F5A454', LW());
    ell(g, 0, 0, 104, 104); inked(g, '#FFF6E6', LW()); text(g, o.label || 'HERO', 0, 6, { size: 64, weight: 900, color: '#B9473F', letter: 2 });
    GFX.sparkles(g, 0, 0, 200, t, 5, '#FFFFFF');
  };
  // ---- a low step stone: a flat, easy step (o.label)
  F.stepStone = function (g, o) {
    if (!enter(g, o)) return; ell(g, 0, 40, 330, 40); g.fillStyle = 'rgba(70,40,20,0.2)'; g.fill();
    g.beginPath(); g.moveTo(-300, 0); g.quadraticCurveTo(-310, -60, -250, -70); g.lineTo(250, -76); g.quadraticCurveTo(310, -66, 300, 0); g.quadraticCurveTo(0, 30, -300, 0); g.closePath(); inked(g, '#C9C2B4', LW() + 1);
    g.beginPath(); g.moveTo(-250, -70); g.quadraticCurveTo(0, -100, 250, -76); g.quadraticCurveTo(0, -50, -250, -70); g.closePath(); inked(g, '#DDD7CA', 4);
    if (o.label) text(g, o.label, 0, -150, { size: 64, weight: 900, color: C.teal });
  };
  // ---- the preparation trap: a wire cage propped on a stick, a shiny notebook as bait (o.snap 0..1 drops the cage)
  F.trap = function (g, o) {
    if (!enter(g, o)) return; const t = o.time || 0, sn = ease.inQuad(clamp(o.snap || 0, 0, 1)), lift = (1 - sn) * 0.32;
    ell(g, 0, 250, 460, 40); g.fillStyle = 'rgba(70,40,20,0.2)'; g.fill();
    // the bait: a shiny notebook with sparkles
    g.save(); g.translate(0, 180); rr(g, -110, -70, 220, 140, 10); inked(g, '#E5933B', LW()); rr(g, -86, -40, 172, 36, 6); inked(g, '#FFFFFF', 3); text(g, 'NEW ME', 0, -22, { size: 26, weight: 900 }); g.restore();
    GFX.sparkles(g, 0, 160, 170, t, 6, '#FFFFFF');
    // the cage: a dome of wire, tipped up on its stick
    g.save(); g.translate(-360, 250); g.rotate(-lift); g.translate(360, 0);
    g.beginPath(); g.moveTo(-360, 0); g.lineTo(-360, -360); g.quadraticCurveTo(0, -620, 360, -360); g.lineTo(360, 0); g.lineWidth = 9; g.strokeStyle = INK; g.stroke();
    for (let i = 0; i <= 8; i++) { const x = -360 + i * 90; const top = -360 - Math.sin(i / 8 * Math.PI) * 130; line(g, x, 0, x, top, 5, '#5A6470'); }
    for (const y of [-120, -240]) line(g, -360, y, 360, y, 5, '#5A6470');
    line(g, -360, 0, 360, 0, 8);
    g.restore();
    if (sn < 0.9) { line(g, 300, 250, 330, 250 - 260 * (1 - sn), 12, INK); line(g, 300, 250, 330, 250 - 260 * (1 - sn), 6, '#C98A55'); }
  };
  // ---- the ARRIVALS board (split flap): the stand-in for SETS.arrivals. o.rows [{who, time, status, from, was, strike, n}], o.flip (one
  // number or per row 0..1: the status flaps), o.clatter 0..1 (every cell spinning: the entrance), o.reason ('DUE TO MONDAY') with
  // o.reasonFlip, o.spin (the MONDAY YOU row's time keeps spinning), o.time (the flaps' seed). Letters 64 px (46 px caps) at scale 1.
  const ALPH = 'ABCDEFGHIJKLMNOPRSTUVWXY0123456789';
  const TILE = 46, FS = 64, RH = 100;
  function flapCell(g, x, y, str, n, k, seed, time, col) {
    // n tiles from x (left), centred on y; k 0..1 the flip (each tile settles in turn); a dark tile with a hinge line
    for (let i = 0; i < n; i++) { const tx = x + i * TILE, ch = str[i] || ' ';
      rr(g, tx + 2, y - 42, TILE - 4, 84, 6); g.fillStyle = C.tile; g.fill(); g.fillStyle = C.tileSh; g.fillRect(tx + 2, y, TILE - 4, 42);
      const settle = n <= 1 ? 1 : 0.3 + 0.65 * i / (n - 1);
      let shown = ch; if (k < settle && k > 0) { const h = FILM.hashStr(seed + '|' + i + '|' + Math.floor(time * 24)); shown = ALPH[h % ALPH.length]; }
      if (shown !== ' ') text(g, shown, tx + TILE / 2, y + 3, { size: FS, weight: 900, color: col || C.flap });
      line(g, tx + 3, y, tx + TILE - 3, y, 2.5, 'rgba(0,0,0,0.55)');
      if (k > 0 && k < settle) { g.save(); g.globalAlpha *= 0.35; g.fillStyle = '#000'; g.fillRect(tx + 2, y - 42 + 84 * ((time * 12 + i * 0.37) % 1) * 0.5, TILE - 4, 8); g.restore(); }
    }
  }
  const STATUS_COL = { EXPECTED: '#9FE3D6', 'NOW ARRIVING': '#FFD27A', POSTPONED: '#FF9A7A', 'NEVER ARRIVES': '#FF9A7A', ARRIVED: '#A6EBB4', DELAYED: '#FFD27A', CANCELLED: '#FF9A7A', SOMEDAY: '#C9C2FF' };
  MON.STATUS_COL = STATUS_COL;
  F.arrivals = function (g, o) {
    const rowsIn = o.rows || MON.boardRows('expected'); const time = o.time || 0;
    const nW = 12, nT = 9, nS = 13, gap = 34, pad = 44, w = pad * 2 + (nW + nT + nS) * TILE + gap * 2, hasR = !!o.reason, h = 124 + rowsIn.length * RH + 26 + (hasR ? RH + 10 : 0);
    g.save(); g.translate(o.x == null ? 960 : o.x, o.y == null ? 360 : o.y); const sc = o.scale || 1; g.scale(sc, sc); g.lineJoin = 'round';
    // hangers
    for (const sd of [-1, 1]) { line(g, sd * (w / 2 - 120), -h / 2 - 500, sd * (w / 2 - 120), -h / 2 + 4, 6, '#3D3F48'); }
    rr(g, -w / 2 + 14, -h / 2 + 18, w, h, 22); g.fillStyle = 'rgba(30,20,20,0.3)'; g.fill();
    rr(g, -w / 2, -h / 2, w, h, 22); inked(g, C.board, LW() + 2);
    // the title bar: a little plane and ARRIVALS
    const ty = -h / 2 + 62; g.save(); g.translate(-w / 2 + pad + 40, ty); g.rotate(0.35); g.beginPath(); g.moveTo(-36, 0); g.lineTo(36, 0); g.moveTo(0, -4); g.lineTo(-10, -32); g.moveTo(0, 4); g.lineTo(-10, 32); g.moveTo(-28, 0); g.lineTo(-36, -12); g.moveTo(-28, 0); g.lineTo(-36, 12); g.lineWidth = 9; g.strokeStyle = C.flap; g.lineCap = 'round'; g.stroke(); g.restore();
    text(g, 'ARRIVALS', -w / 2 + pad + 100, ty + 2, { size: 76, weight: 900, align: 'left', color: C.flap, letter: 8 });
    const clk = Math.floor(time) % 2 ? ':' : ' '; text(g, '04' + clk + '59', w / 2 - pad, ty + 2, { size: 56, weight: 900, align: 'right', color: '#9AA3AA' });
    line(g, -w / 2 + 20, -h / 2 + 120, w / 2 - 20, -h / 2 + 120, 3, '#4A4D5A');
    const clat = clamp(o.clatter || 0, 0, 1);
    rowsIn.forEach((r, i) => {
      const y = -h / 2 + 124 + 16 + RH / 2 + i * RH, fk = Array.isArray(o.flip) ? (o.flip[i] == null ? 1 : o.flip[i]) : (i === 0 ? (o.flip == null ? 1 : o.flip) : 1);
      const ck = clat > 0 && clat < 1 ? clat : 1;
      if (i === 0) { rr(g, -w / 2 + 12, y - 50, w - 24, 100, 12); g.fillStyle = 'rgba(255,231,179,0.08)'; g.fill(); }
      let x = -w / 2 + pad;
      flapCell(g, x, y, r.who.padEnd(nW), nW, ck, 'w' + i, time, i === 0 ? '#FFFFFF' : C.flap); x += nW * TILE + gap;
      const tstr = r.was && r.strike ? (r.was + ' ' + r.time) : r.time;
      flapCell(g, x, y, (r.spin ? r.time : tstr).padEnd(nT), nT, r.spin ? ((time * 1.7) % 1) * 0.6 : Math.min(ck, r.was ? 1 : fk), 't' + i, time);
      if (r.was && r.strike > 0) { const n0 = r.was.length; strike(g, x - 4, x + n0 * TILE + 4, y + 2, r.strike, 10); }
      x += nT * TILE + gap;
      const st = (fk < 1 && r.from && fk <= 0) ? r.from : r.status; const shownSt = fk <= 0 && r.from ? r.from : st;
      flapCell(g, x, y, shownSt.padEnd(nS), nS, Math.min(ck, fk <= 0 ? 1 : fk), 's' + i + shownSt, time, STATUS_COL[shownSt.replace(/ ×\d+$/, '')] || C.flap);
    });
    if (hasR) { const y = -h / 2 + 124 + 16 + RH / 2 + rowsIn.length * RH + 10, rk = o.reasonFlip == null ? 1 : clamp(o.reasonFlip, 0, 1);
      line(g, -w / 2 + 20, y - 58, w / 2 - 20, y - 58, 3, '#4A4D5A');
      flapCell(g, -w / 2 + pad + (nW + nT) * TILE + gap * 2 - 7 * TILE, y, String(o.reason).padEnd(nS + 7), nS + 7, rk, 'r', time, '#FF9A7A'); }
    g.restore(); return { w: w * sc, h: h * sc };
  };
  // the board's rows for each state of the gag (MONDAY YOU on top; the fillers are fixed)
  const FILL = [{ who: 'NEW YEAR YOU', time: 'JAN 01', status: 'DELAYED' }, { who: 'SUMMER BODY', time: 'JUN 01', status: 'CANCELLED' }, { who: 'RICH YOU', time: 'SOON', status: 'SOMEDAY' }];
  MON.STATES = {
    expected: { who: 'MONDAY YOU', time: 'MON 05:00', status: 'EXPECTED' },
    arriving: { who: 'MONDAY YOU', time: 'MON 05:00', status: 'NOW ARRIVING' },
    postponed: { who: 'MONDAY YOU', time: 'MON 05:00', status: 'POSTPONED' },
    due: { who: 'MONDAY YOU', time: 'MON 05:00', status: 'POSTPONED' },
    x40: { who: 'MONDAY YOU', time: 'MON 05:00', status: 'POSTPONED ×40' },
    never: { who: 'MONDAY YOU', time: 'MON 05:00', status: 'NEVER ARRIVES', spin: true },
    arrived: { who: 'MONDAY YOU', time: 'TUE', was: 'MON', status: 'ARRIVED' },
  };
  MON.boardRows = function (state, o) {
    o = o || {}; const r0 = Object.assign({}, MON.STATES[state] || MON.STATES.expected); if (o.prev) r0.from = (MON.STATES[o.prev] || {}).status;
    if (state === 'x40' && o.n != null) r0.status = 'POSTPONED ×' + Math.max(1, Math.round(o.n));
    if (o.strike != null) r0.strike = o.strike;
    return [r0].concat(FILL.map(f => Object.assign({}, f)));
  };
  // ---- the running gag: the board drops in from the top at o.t0 with a clatter of flaps (the same every time), its status flips at o.tFlip
  // from o.prev to o.state; o.tReason flips the DUE TO MONDAY row; o.out lifts it away. Screen space, the fixed place and width (MON.BOARD).
  MON.BOARD = { x: 960, y: 352, scale: 0.98 };
  MON.board = function (c, o) {
    o = o || {}; const t = c.t, t0 = o.t0 == null ? c.shot.at : o.t0; if (t < t0) return null;
    c.screen(); const g = c.g;
    const drop = seg(t, t0, t0 + 0.5), e = drop >= 1 ? 1 : ease.outBack(drop, 1.25), out = o.out != null ? ease.inBack(seg(t, o.out, o.out + 0.4), 1.4) : 0;
    const dy = -820 * (1 - e) - 900 * out, sway = drop < 1 ? 0 : Math.sin((t - t0 - 0.5) * 7) * Math.exp(-(t - t0 - 0.5) * 3) * 0.012;
    const clatter = seg(t, t0 + 0.05, t0 + 0.75);
    const fk = o.tFlip != null ? seg(t, o.tFlip, o.tFlip + 0.7) : 1;
    const rows = MON.boardRows(o.state, { prev: o.tFlip != null ? (o.prev || 'expected') : null, n: o.n, strike: o.strike });
    const ko = { x: MON.BOARD.x, y: MON.BOARD.y + dy, scale: MON.BOARD.scale, rows, flip: [o.tFlip != null ? (t < o.tFlip ? 0 : fk) : 1, 1, 1, 1], clatter, time: t, k: 1, rot: sway };
    if (o.reason) { ko.reason = o.reason; ko.reasonFlip = o.tReason != null ? seg(t, o.tReason, o.tReason + 0.7) : 1; if (o.tReason != null && t < o.tReason) delete ko.reason; }
    g.save(); if (sway) { g.translate(960, -200); g.rotate(sway); g.translate(-960, 200); }
    const r = MON.raw(g, 'arrivals', ko, t); g.restore(); c.reset(); return r;
  };
  // the board over the arrivals hall (carpet out by default): the one place the gag lives
  MON.boardShot = function (c, o) {
    o = o || {}; const g = c.g; MON.hall(c, { carpet: o.carpet == null ? 1 : o.carpet });
    if (o.below) o.below(c);
    MON.hallFront(c, {});
    g.save(); g.fillStyle = 'rgba(40,30,40,0.18)'; g.fillRect(0, 0, W, 700); g.restore();
    return MON.board(c, o);
  };
  MON.hall = (c, o) => c.set('arrivalsHall', Object.assign({ carpet: 1 }, o || {}));
  MON.hallFront = (c, o) => c.setFront('arrivalsHall', o || {});
  MON.museum = (c, o) => c.set('museum', o || {});
  MON.museumFront = (c, o) => c.setFront('museum', o || {});
  MON.desk = (c, o) => c.set('desk', Object.assign({ tod: 'evening' }, o || {}));
  MON.deskFront = (c, o) => c.setFront('desk', Object.assign({ tod: 'evening' }, o || {}));
  MON.anchor = (c, set, name) => { const D = { arrivalsHall: MON.HALL, museum: MON.MUSEUM, desk: MON.DESK }[set]; const fb = D && D[name]; return c.anchor(set, name, fb ? [fb.x, fb.y, fb.s] : null); };

  // ================================================================ small staging
  // the stamp hovering over a page, threatening (it bobs, its shadow under it): world (x, y) the stamp's face
  MON.hoverStamp = function (c, x, y, word, k) {
    if (k <= 0) return; const g = c.g, t = c.t, bob = Math.sin(t * 3.2) * 16; g.save(); g.globalAlpha *= clamp(k * 3, 0, 1);
    ell(g, x, y + 170, 150 * (1 - bob / 200), 22); g.fillStyle = 'rgba(70,32,16,0.2)'; g.fill();
    g.translate(x, y - 60 * (1 - ease.outCubic(k)) + bob); g.rotate(-0.08);
    rr(g, -40, -230, 80, 120, 30); inked(g, '#8A5A3E', LW()); ell(g, 0, -250, 70, 34); inked(g, '#9C6A48', LW());
    rr(g, -170, -120, 340, 60, 14); inked(g, '#5A3E2E', LW()); rr(g, -180, -64, 360, 130, 14); inked(g, '#FFFFFF', LW());
    text(g, word, 0, 4, { size: 92, weight: 900, color: C.red, letter: 6 }); rr(g, -160, -48, 320, 100, 10); g.lineWidth = 6; g.strokeStyle = C.red; g.stroke();
    g.restore();
  };
  // a spotlight: a soft cone from above onto (x, floor y), k 0..1; o.dark darkens the rest of the frame
  MON.spot = function (c, x, y, k, o) {
    if (k <= 0) return; o = o || {}; const g = c.g, w0 = o.w0 || 80, w1 = o.w1 || 300;
    if (o.dark) { g.save(); g.fillStyle = `rgba(20,16,30,${o.dark * k})`; g.beginPath(); g.rect(-200, -200, W + 400, H + 400); g.moveTo(x - w0, -10); g.lineTo(x - w1, y); g.ellipse(x, y, w1, 50, 0, Math.PI, 0, true); g.lineTo(x + w0, -10); g.closePath(); g.fill('evenodd'); g.restore(); }
    g.save(); g.globalCompositeOperation = 'screen'; g.globalAlpha = k;
    const gr = g.createLinearGradient(0, 0, 0, y); gr.addColorStop(0, 'rgba(255,244,210,0.75)'); gr.addColorStop(1, 'rgba(255,244,210,0.25)');
    g.fillStyle = gr; g.beginPath(); g.moveTo(x - w0, -10); g.lineTo(x + w0, -10); g.lineTo(x + w1, y); g.lineTo(x - w1, y); g.closePath(); g.fill();
    ell(g, x, y, w1, 50); g.fillStyle = 'rgba(255,240,200,0.6)'; g.fill(); g.restore();
  };
  // a dream bubble (a cloud with trailing puffs toward `from`), its inside drawn by inside(g) clipped to it; k 0..1 grows it
  MON.dream = function (c, x, y, r, k, inside, from) {
    if (k <= 0) return; const g = c.g, e = ease.outBack(clamp(k, 0, 1), 1.6), R = r * e;
    if (from) for (let i = 1; i <= 3; i++) { const u = i / 4, px = lerp(from[0], x, u * 0.8), py = lerp(from[1], y, u * 0.8); if (k * 3 > i - 1) { ell(g, px, py, 14 + i * 9, 12 + i * 8); inked(g, '#FFFFFF', 4.5); } }
    const path = () => { g.beginPath(); const n = 12; for (let i = 0; i < n; i++) { const a = i / n * TAU, px = x + Math.cos(a) * R * 1.12, py = y + Math.sin(a) * R * 0.82; g.moveTo(px + R * 0.3, py); g.arc(px, py, R * 0.3, 0, TAU); } g.moveTo(x + R * 1.12, y); g.ellipse(x, y, R * 1.12, R * 0.82, 0, 0, TAU); };
    g.save(); path(); g.lineWidth = LW() * 2 + 2; g.strokeStyle = INK; g.stroke(); g.fillStyle = '#FFFFFF'; g.fill(); g.restore();
    g.save(); g.beginPath(); g.ellipse(x, y, R * 1.08, R * 0.78, 0, 0, TAU); g.clip(); inside(g, R); g.restore();
  };
  // the living room in the morning, sparkling (the dream's inside), cached
  MON.cleanFlat = function (g, x, y, w, h, t) {
    const cv = FILM.cache('mon|cleanflat', q => { const S = SK('living'); if (S) { S(q, { tod: 'morning' }); const F2 = SK('livingFront'); if (F2) F2(q, { tod: 'morning' }); } else { q.fillStyle = '#F2D7B4'; q.fillRect(0, 0, W, H); } });
    g.drawImage(cv, x, y, w, h); GFX.sparkles(g, x + w * 0.35, y + h * 0.5, w * 0.3, t, 6, '#FFFFFF'); GFX.sparkles(g, x + w * 0.7, y + h * 0.7, w * 0.25, t + 1.3, 5, '#FFFFFF');
  };
  // a soft veil and blur of any room (the sincere beats, the end screen), cached
  MON.soften = function (c, key, draw, blur, veil) { const cv = FILM.cache('mon|soft|' + key, q => { q.filter = `blur(${blur == null ? 10 : blur}px)`; draw(q); q.filter = 'none'; q.fillStyle = `rgba(255,246,230,${veil == null ? 0.35 : veil})`; q.fillRect(0, 0, W, H); }); c.g.drawImage(cv, 0, 0); };
  MON.softLiving = function (c, tod, veil, blur) { MON.soften(c, 'living|' + tod + '|' + veil + '|' + blur, q => { const S = SK('living'); if (S) { S(q, { tod }); const F2 = SK('livingFront'); if (F2) F2(q, { tod }); } else { q.fillStyle = '#C19280'; q.fillRect(0, 0, W, H); } }, blur, veil); };
  // freeze the frame the timeline showed at t (drained grey), for "Quick pause" and the record scratch
  MON.freeze = function (c, key, at, k) { const cv = FILM.cache('mon|freeze|' + key, q => { FILM.drawShotTime(q, at); }); const g = c.g; g.save(); g.setTransform(1, 0, 0, 1, 0, 0); g.drawImage(cv, 0, 0); g.restore(); if (k > 0) YC.drain(c, k); };
  // a little label pill in world space (names on screen), sliding in (no squash pop)
  MON.tag = (c, x, y, label, t0, o) => STAGE.tag(c, x, y, label, Object.assign({ t0, anim: 'slide', from: 160 }, o || {}));
  // a comment bubble (the closing question): o.text typed in with o.type 0..1
  MON.comment = function (g, x, y, s, o) {
    o = o || {}; const k = clamp(o.k == null ? 1 : o.k, 0, 1); if (k <= 0) return; g.save(); g.translate(x, y + (1 - ease.outCubic(k)) * 60); g.scale(s, s); g.globalAlpha *= clamp(k * 3, 0, 1);
    const w = 760, h = 300; rr(g, -w / 2 + 12, -h / 2 + 16, w, h, 40); g.fillStyle = 'rgba(70,32,16,0.22)'; g.fill();
    g.beginPath(); g.roundRect(-w / 2, -h / 2, w, h, 40); g.moveTo(-w / 2 + 90, h / 2 - 4); g.lineTo(-w / 2 + 40, h / 2 + 80); g.lineTo(-w / 2 + 180, h / 2 - 4); inked(g, '#FFFFFF', LW() + 1);
    g.beginPath(); g.moveTo(-w / 2 + 96, h / 2 - 3); g.lineTo(-w / 2 + 174, h / 2 - 3); g.lineWidth = 9; g.strokeStyle = '#FFFFFF'; g.stroke();
    ell(g, -w / 2 + 90, -h / 2 + 90, 46, 46); inked(g, '#E5933B', 4); text(g, 'A', -w / 2 + 90, -h / 2 + 94, { size: 50, weight: 900, color: '#FFFFFF' });
    text(g, '@viewer', -w / 2 + 160, -h / 2 + 76, { size: 44, weight: 900, align: 'left', color: C.grey });
    const s0 = String(o.text || 'learning guitar'), shown = s0.slice(0, Math.round(s0.length * clamp(o.type == null ? 1 : o.type, 0, 1)));
    text(g, shown, -w / 2 + 60, 40, { size: 72, weight: 900, align: 'left' });
    g.restore();
  };

  // ================================================================ the end screen
  // the flat softened behind the right two-thirds, you small at the left with an idle loop, the notebook open on the table
  MON.endScreen = function (c, o) {
    o = o || {}; const t = c.t, g = c.g; MON.softLiving(c, 'evening', 0.5, 14);
    const waving = o.waveUntil != null && t < o.waveUntil;
    const idle = { dy: -FILM.breath(t, 1) * 2.6, nod: 0.18 * FILM.wob(t, 0.3, 23), turn: 0.08 + 0.14 * FILM.wob(t, 0.15, 29) };
    // the notebook open on a little side table beside you
    rr(g, 520, 760, 220, 22, 8); inked(g, '#C98A55', 5); line(g, 560, 782, 550, 1000, 10); line(g, 700, 782, 710, 1000, 10);
    g.save(); g.translate(630, 752); for (const sd of [-1, 1]) { g.beginPath(); g.moveTo(0, 0); g.lineTo(sd * 96, -10); g.lineTo(sd * 90, -60); g.lineTo(0, -52); g.closePath(); inked(g, '#FFFDF5', 4); for (let i = 0; i < 3; i++) line(g, sd * 14, -18 - i * 12, sd * 78, -22 - i * 12, 2.5, '#BFD9E6'); } line(g, -70, -36, -20, -34, 3.5, C.teal); g.restore();
    return MON.you(c, Object.assign({ x: 330, y: 1000, s: 0.78, face: 1, pose: waving ? 'wave' : 'stand', expr: waving ? 'happy' : 'sweet', look: waving ? [0, 0] : [0.4, 0.2] }, idle));
  };
})(window);
