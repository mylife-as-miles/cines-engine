/* YOUR MUM DISCOVERS WHATSAPP — this video's staging (global MUM) and the stand-ins for the kit pieces the Characters and Sets
   agents are drawing now. Every stand-in is guarded the same way as the earlier episodes' (film/yc.js, film/told.js): when
   kit/pov.js has the id, pose, holding, expression or POV.<prop>, or kit/sets.js has SETS.<name> or the phone mode, the kit's piece
   draws and the stand-in steps aside, so each lands without a sequence edit. strip.js lists the stand-ins still drawing.

   "You": MUM.you(c, o) draws the role 'you' (ART.YOU = 'hero' in film/art.js). Mum is the Seven Days 'mum', "that man" 'stranger',
     the family 'dad', 'sis', 'aunt', 'cousin' (recoloured Seven Days faces until the kit draws them: ART.VARIANTS).
   Figures: MUM.fig(c, who, o) is c.fig with stand-ins for the new holdings (phone_far {glassesDown}, phone_sandwich, phone_heart,
     lemon_water, notebook), poses (one_finger_type, lean_in) and expressions (concentrate, delighted, proud_mum, serene, cheeky).
     MUM.sofa(c, setOpts, figOpts): you on the living-room sofa, the coffee table (livingFront) drawn after.
   Sets: MUM.kitchen(c, o) (mumKitchen; anchors kettle, door, table, with o.doorOpen 0..1 and o.night 0..1; a stand-in door and the
     night grade until the kit has them) and MUM.kitchenFront(c, o) (the island / table in front, after the figures).
     MUM.bedroom(c, o) (o.tod 'dawn': the kit's dawn, else the night room with the pink of sunrise at the window).
   Phone: MUM.phone(c, mode, o): SETS.phoneScreen in that mode when the kit draws it, else the stand-in painted into the kit phone's
     screen. Modes thread {contact, sub, messages, typing, scroll, star}, typing, voiceNote {progress, at, dur, mark}, group {group,
     members, messages}, welcome, deleting {draft, del 0..1, sent}, record {secs, k}; the kit's own call and lock. Messages:
     {who: 'mum'|'me'|name, text, img: 'rose'|'cat'|'lemon', forwarded, voice: '9:00', heart, star, k}. MUM.THREAD: Mum's thread,
     growing across the video (MUM.thread(n) = her first n messages).
   Cards: MUM.card(c, name, o): SETS[name](g, o) or the stand-in, in the current transform (o.x, o.y, o.scale, o.k 0..1 in, 1..2 out,
     o.time the clock): messageCard {n, alarm}, forwardCard {kind 'cure'|'destroy', strike, label}, chainCard, heartMonitor {bpm},
     thoughtBubble {icon 'thermometer'|'fire'|'calendar'|'gossip', tail}, bossBar {label, hp}, breathMeter {level, n}, subscribeButton
     {press, done}, topicCard {icon 'cake'|'car'|'jacket'|'tomato', label}, notebook {lines, page}; and the kit's stepCard, calendar,
     commentJar, translateCard.
   The running gag: MUM.msgShot(c, n, o): the MESSAGE n card popping in at the left with the same entrance every time (cue msg_card),
     Mum's thread on the phone at the right gaining message n.
   Props: MUM.prop(g, name, x, y, s, o) (rose, wavingCat, lemon, tomato, kettle: POV.<name> when the kit has it); MUM.image(g, kind,
     x, y, w, h, o): the forwarded pictures (the glitter rose, the waving cat, the haloed lemon) as a phone shows them.
   Flat fills, thick even ink, the series palette; deterministic (no Math.random, no clock). Text at least 48 px (titles 64 px). */
(function (global) {
  'use strict';
  const FILM = global.FILM, ART = global.ART, GFX = global.GFX, STAGE = global.STAGE, YC = global.YC;
  const W = FILM.WIDTH, H = FILM.HEIGHT, TAU = Math.PI * 2, INK = '#1c1c1c';
  const { rr, inked, text, rows } = GFX; const { clamp, seg, ease, lerp } = FILM;
  const FONT = GFX.FONT;
  const LW = () => (global.POV && global.POV.LW && global.POV.LW.figure) || 5;
  const SK = name => (typeof global.SETS !== 'undefined' && global.SETS && typeof global.SETS[name] === 'function') ? global.SETS[name] : null;
  const POVk = () => (typeof global.POV !== 'undefined' && global.POV) || null;
  const PV = name => { const P = POVk(); if (!P) return null; if (typeof P[name] === 'function') return P[name]; if (P.PROPS && typeof P.PROPS[name] === 'function') return P.PROPS[name]; return null; };
  const ell = (g, x, y, rx, ry, rot) => { g.beginPath(); g.ellipse(x, y, Math.max(0.1, rx), Math.max(0.1, ry), rot || 0, 0, TAU); };
  const line = (g, x0, y0, x1, y1, w, col) => { g.beginPath(); g.moveTo(x0, y0); g.lineTo(x1, y1); g.lineWidth = w || LW(); g.strokeStyle = col || INK; g.lineCap = 'round'; g.stroke(); };
  const MUM = global.MUM = { SK, PV };
  const stood = k => { ART.placeholders.fig[k] = 1; };
  const stoodSet = k => { ART.placeholders.set[k] = 1; };
  MUM.C = { teal: '#3A8594', tealPale: '#CFE9F1', red: '#D9443B', pink: '#F08BB0', rose: '#E8507A', gold: '#F4BF54', cream: '#FFF8EC', paper: '#FBF3E7', grey: '#7B848C', lemon: '#F7D44C', lemonSh: '#E4B92E', leaf: '#77B86A' };
  const C = MUM.C;
  MUM.k = (t, t0, d) => seg(t, t0, t0 + (d || 0.4));

  // ================================================================ what the kits draw
  const FEAT = { pose: 'poses', holding: 'holdings', expr: 'expressions', who: 'who' };
  MUM.povHas = function (kind, name) {
    const P = POVk(); if (!P) return false;
    if (typeof P.supports === 'function') { try { if (P.supports(kind === 'expr' ? 'expression' : kind, name)) return true; } catch (e) { } }
    const F = P.FEATURES && P.FEATURES[FEAT[kind] || kind]; if (Array.isArray(F) && F.includes(name)) return true;
    if (kind === 'pose') return !!(P.POSES && P.POSES[name]);
    if (kind === 'holding') return !!((P.HOLD && P.HOLD[name]));
    if (kind === 'expr') return !!(P.EXPR && P.EXPR[name]);
    if (kind === 'who') return !!(P.CAST && P.CAST[name]);
    return false;
  };
  // does SETS.phoneScreen draw this mode? (the kit's list when it publishes one, else a one-off probe: the mode drawn small against
  // the lock screen; an unknown mode falls through to the lock screen)
  const probe = {};
  MUM.phoneHas = function (mode) {
    if (mode in probe) return probe[mode];
    const f = SK('phoneScreen'); if (!f) return (probe[mode] = false);
    if (['lock', 'chat', 'call', 'bank'].includes(mode)) return (probe[mode] = true);
    const S = global.SETS, list = S.PHONE_MODES || S.phoneModes || (S.FEATURES && (S.FEATURES.phoneModes || S.FEATURES.phone));
    if (Array.isArray(list)) return (probe[mode] = list.includes(mode));
    const draw = m => { const cv = FILM.makeCanvas(192, 270); const g = cv.getContext('2d'); g.translate(96, 135); g.scale(0.25, 0.25); g.translate(-960, -540);
      try { f(g, { mode: m, bg: false, t: 0, time: '6:00', contact: 'Mum', messages: [{ who: 'mum', text: 'Hello' }] }); } catch (e) { } return g.getImageData(0, 0, 192, 270).data; };
    const a = draw(mode), b = draw('lock'); let d = 0;
    for (let i = 0; i < a.length; i += 4) if (Math.abs(a[i] - b[i]) + Math.abs(a[i + 1] - b[i + 1]) + Math.abs(a[i + 2] - b[i + 2]) > 40) d++;
    return (probe[mode] = d > 60);
  };

  // ================================================================ figures
  const EXPR_SUB = { concentrate: 'firm', delighted: 'happy', proud_mum: 'proud', serene: 'serene', cheeky: 'smug', touched: 'sweet' };
  // a holding the kit lacks -> {hold, pose, override} from what it has
  const HOLD_SUB = {
    phone_far: o => ({ hold: 'phone_out' }),
    phone_sandwich: o => ({ hold: 'phone_front' }),
    phone_heart: o => (/sit/.test(String(o.pose || '')) ? { hold: 'phone_front' } : { hold: null, pose: 'hand_chest', fling: 0 }),
    lemon_water: o => ({ hold: o.sip ? 'sip' : 'cup' }),
    notebook: o => ({ hold: 'book' }),
  };
  const POSE_SUB = {
    one_finger_type: o => (/sit/.test(String(o.base || '')) ? { pose: o.base, hold: 'phone_front' } : { pose: 'hold_phone' }),
    lean_in: o => ({ pose: P => (oo => Object.assign(P.POSES[o.base && P.POSES[o.base] ? o.base : 'sit_sofa'](oo), { lean: 0.12 })) }),
  };
  MUM.fig = function (c, who, o) {
    o = Object.assign({}, o || {}); const P = POVk();
    if (P && o.expr && !MUM.povHas('expr', o.expr) && EXPR_SUB[o.expr]) { stood('expr ' + o.expr + ' (stand-in)'); o.expr = EXPR_SUB[o.expr]; }
    if (P && typeof o.pose === 'string' && POSE_SUB[o.pose] && !MUM.povHas('pose', o.pose)) {
      stood('pose ' + o.pose + ' (stand-in)'); const sub = POSE_SUB[o.pose](o); o.pose = typeof sub.pose === 'function' ? sub.pose(P) : sub.pose; if (sub.hold && !o.hold) o.hold = sub.hold;
    }
    if (P && o.hold && HOLD_SUB[o.hold] && !MUM.povHas('holding', o.hold)) {
      stood('holding ' + o.hold + ' (stand-in)'); const sub = HOLD_SUB[o.hold](o); o.hold = sub.hold; if (sub.pose) o.pose = sub.pose; if (sub.fling != null) o.fling = sub.fling;
    }
    if (P && o.sofaLean) { const L = o.sofaLean, b = typeof o.pose === 'string' && P.POSES[o.pose] ? o.pose : 'sit_sofa'; o.pose = oo => Object.assign(P.POSES[b](oo), { lean: L }); }
    delete o.base; delete o.sofaLean;
    return c.fig(who, o);
  };
  MUM.you = (c, o) => MUM.fig(c, 'you', o);
  // reading the phone: o.mood 'amused' | 'puzzled' | 'touched' (the kit's phone_read when it has it, else phone_front, eyes on it)
  MUM.read = function (mood, extra) {
    const o = Object.assign({}, extra || {});
    if (MUM.povHas('holding', 'phone_read')) return Object.assign({ hold: 'phone_read', expr: mood && MUM.povHas('expr', mood) ? mood : 'neutral', look: [0.1, 0.95], nod: 0.5, phoneGlow: 1 }, o);
    stood('holding phone_read (stand-in)');
    const EX = { amused: 'happy', puzzled: 'confused', touched: 'sweet' };
    return Object.assign({ hold: 'phone_front', expr: EX[mood] || 'neutral', look: [0.15, 0.9], nod: 0.25, phoneGlow: 1 }, o);
  };
  // you on the living-room sofa: the set, you on the right seat (seatAt), then the coffee table in front
  MUM.sofa = function (c, so, fo) {
    so = Object.assign({ tod: 'evening' }, so || {}); c.set('living', so);
    const a = c.anchor('living', (fo && fo.seatName) || 'sofa_seat_r');
    const f = MUM.fig(c, 'you', Object.assign({ x: a.x, y: 990, s: a.s, seatAt: { x: a.x, y: a.y }, face: 1, pose: 'sit_sofa', base: 'sit_sofa', expr: 'neutral', tint: ART.tintFor(c, 'living') }, fo || {}));
    if (!(fo && fo.noFront)) c.setFront('living', so);
    return f;
  };
  // the head point of a drawn figure
  MUM.head = f => ART.head(null, f);

  // ================================================================ Mum's kitchen (the Seven Days room) with the new anchors
  MUM.KITCHEN = { kettle: { x: 495, y: 470, s: 1, spout: [398, 528] }, door: { x: 1735, y: 885, s: 0.95 }, table: { x: 960, y: 836, s: 1 }, stove: { x: 495, y: 985, s: 1 }, center: { x: 960, y: 985, s: 1 }, left: { x: 600, y: 985, s: 1 }, right: { x: 1320, y: 985, s: 1 } };
  const kitHasDoor = r => !!(r && (r.anchorsSet || r.anchors) && (r.anchorsSet || r.anchors).door);
  const setAn = r => (r && (r.anchorsSet || r.anchors)) || {};
  // the kit's options for this video's kitchen: the door always there (continuity), o.night >= 0.5 -> tod 'night', > 0 -> 'evening',
  // o.table (the table in front instead of the island), o.stove (the pot on the hob), o.whistle 0..1 (the kettle)
  const kitTod = () => /KIT_TOD|tod/.test(String(SK('mumKitchen')));
  function kitchenOpts(o) {
    const k = Object.assign({}, o); k.door = true; if (k.doorOpen == null) k.doorOpen = 0;
    const n = clamp(o.night || 0, 0, 1); if (!k.tod && n > 0 && kitTod()) k.tod = n >= 0.5 ? 'night' : 'evening';
    delete k.night; delete k.lamp; return k;
  }
  MUM.kitchen = function (c, o) {
    o = Object.assign({}, o || {}); const ko = kitchenOpts(o); const r = c.set('mumKitchen', ko) || {};
    const an = Object.assign({}, MUM.KITCHEN, setAn(r));
    if (an.kettleSpout) an.kettle = Object.assign({}, an.kettle, { spout: [an.kettleSpout.x, an.kettleSpout.y], kit: true });
    else if (!setAn(r).kettle) an.kettle = MUM.KITCHEN.kettle;
    if (!kitHasDoor(r)) { stoodSet('mumKitchen door (stand-in)'); kitchenDoor(c.g, o.doorOpen || 0, o.night || 0); an.door = MUM.KITCHEN.door; }
    if (!setAn(r).table) an.table = MUM.KITCHEN.table;
    const n = clamp(o.night || 0, 0, 1); if (n > 0 && !ko.tod) { stoodSet('mumKitchen night (stand-in grade)'); nightGrade(c, n, o.lamp); }
    MUM._kitchen = { an, r, night: ko.tod ? 0 : n, ko };
    return { r, anchors: an, tint: r.tint || null };
  };
  // the stand-in door where the fridge stands, swinging into the room (open 0..1); its dark gap shows the hall
  function kitchenDoor(g, open, night) {
    const x0 = 1600, x1 = 1880, y0 = 150, y1 = 885; g.save(); g.lineJoin = 'round';
    rr(g, x0 - 22, y0 - 22, x1 - x0 + 44, y1 - y0 + 22, 10); inked(g, '#E8CFA6', 4);
    rr(g, x0, y0, x1 - x0, y1 - y0, 4); inked(g, '#5A4638', 4);
    const k = clamp(open, 0, 1), w = (x1 - x0) * Math.cos(k * 1.25);
    g.beginPath(); g.moveTo(x0, y0); g.lineTo(x0 + w, y0 + 18 * k); g.lineTo(x0 + w, y1 + 6 * k); g.lineTo(x0, y1); g.closePath(); inked(g, '#C98E5A', 4);
    if (w > 60) { rr(g, x0 + 30 * (w / (x1 - x0)), y0 + 60, w - 60 * (w / (x1 - x0)), 260, 6); inked(g, '#B9814F', 3); rr(g, x0 + 30 * (w / (x1 - x0)), y0 + 380, w - 60 * (w / (x1 - x0)), 300, 6); inked(g, '#B9814F', 3); ell(g, x0 + w - 30 * (w / (x1 - x0)), (y0 + y1) / 2 + 40, 12, 12); inked(g, '#E3C38E', 3); }
    g.restore();
  }
  // the kitchen at night: a cool multiply, a warm pool under the pendant lamp over the table
  function nightGrade(c, k, lamp) {
    const g = c.g; g.save(); g.globalCompositeOperation = 'multiply'; g.fillStyle = `rgba(70,78,140,${0.55 * k})`; g.fillRect(-200, -200, W + 400, H + 400); g.restore();
    if (lamp !== false) { g.save(); g.globalCompositeOperation = 'screen'; const lx = lamp && lamp.x || 960, ly = lamp && lamp.y || 560; const gr = g.createRadialGradient(lx, ly, 20, lx, ly, 560); gr.addColorStop(0, `rgba(255,206,130,${0.55 * k})`); gr.addColorStop(1, 'rgba(255,206,130,0)'); g.fillStyle = gr; g.fillRect(lx - 600, ly - 600, 1200, 1200); g.restore(); }
  }
  MUM.nightGrade = nightGrade;
  MUM.kitchenFront = function (c, o) { const r = c.setFront('mumKitchen', kitchenOpts(o || {})); const k = MUM._kitchen; if (k && k.night > 0 && !/night|tod/.test(String(SK('mumKitchen')))) { const g = c.g; g.save(); g.beginPath(); g.rect(420, 820, 1080, 300); g.clip(); nightGrade(c, k.night, (o && o.lamp)); g.restore(); } return r; };
  // the kettle on the counter whistling: steam puffs from the spout, a little rattle of the lid, k 0..1 the whistle
  MUM.steam = function (g, x, y, k, t, s) {
    if (k <= 0) return; s = s || 1; g.save(); g.lineCap = 'round';
    for (let i = 0; i < 6; i++) { const u = ((t * 1.4 + i / 6) % 1), px = x - (40 + u * 220) * s, py = y - (20 + u * 160) * s + Math.sin(u * 7 + i) * 14 * s, r = (16 + u * 40) * s;
      g.globalAlpha = k * (1 - u) * 0.9; ell(g, px, py, r, r * 0.8); g.fillStyle = '#FFFFFF'; g.fill(); g.lineWidth = 3; g.strokeStyle = 'rgba(28,28,28,0.35)'; g.stroke(); }
    g.globalAlpha = k; for (let i = 0; i < 3; i++) { const a = -2.6 + i * 0.35 + Math.sin(t * 30 + i) * 0.05; line(g, x + Math.cos(a) * 30 * s, y + Math.sin(a) * 30 * s, x + Math.cos(a) * 70 * s, y + Math.sin(a) * 70 * s, 6, INK); }
    g.restore();
  };

  // ================================================================ the bedroom at dawn
  MUM.bedroom = function (c, o) {
    o = Object.assign({}, o || {}); const dawn = o.tod === 'dawn', kitDawn = dawn && /dawn/.test(String(SK('bedroom')));
    const so = Object.assign({}, o); if (dawn && !kitDawn) { so.tod = 'night'; so.lamp = false; }
    const r = c.set('bedroom', so);
    if (dawn && !kitDawn) { stoodSet('bedroom dawn (stand-in grade)'); const g = c.g, w = c.anchor('bedroom', 'window', [940, 305]);
      g.save(); g.globalCompositeOperation = 'screen'; const gr = g.createRadialGradient(w.x, w.y + 40, 30, w.x, w.y + 40, 900); gr.addColorStop(0, 'rgba(255,150,120,0.55)'); gr.addColorStop(0.5, 'rgba(240,120,130,0.22)'); gr.addColorStop(1, 'rgba(240,120,130,0)'); g.fillStyle = gr; g.fillRect(-200, -200, W + 400, H + 400); g.restore(); }
    return r;
  };
  MUM.bedroomFront = (c, o) => { o = Object.assign({}, o || {}); if (o.tod === 'dawn' && !/dawn/.test(String(SK('bedroom')))) { o.tod = 'night'; o.lamp = false; } return c.setFront('bedroom', o); };

  // ================================================================ props
  MUM.prop = function (g, name, x, y, s, o) {
    o = o || {}; const f = PV(name);
    if (f) { try { g.save(); const r = f(g, x, y, s, o); g.restore(); return r; } catch (e) { g.restore(); FILM.warn('POV.' + name + ': ' + e.message); } }
    if (!PROP[name]) return null; stood('prop ' + name + ' (engine stand-in)'); g.save(); g.translate(x, y); g.scale(s, s); g.lineJoin = 'round'; g.lineCap = 'round'; const r = PROP[name](g, o); g.restore(); return r;
  };
  const PROP = {};
  // a pink rose on a stem with two leaves; (0, 0) the bloom's centre, s = 1 about 200 px across
  PROP.rose = function (g, o) {
    const lw = LW(); g.save(); g.beginPath(); g.moveTo(0, 60); g.quadraticCurveTo(-14, 200, 6, 330); g.lineWidth = 16; g.strokeStyle = INK; g.stroke(); g.lineWidth = 8; g.strokeStyle = '#5FA05A'; g.stroke();
    for (const [lx, ly, a] of [[-6, 170, -0.7], [4, 240, 0.8]]) { g.save(); g.translate(lx, ly); g.rotate(a); ell(g, a < 0 ? -50 : 50, 0, 52, 22); inked(g, '#77B86A', 4); g.restore(); }
    g.restore();
    const pet = (r, n, rot, col) => { for (let i = 0; i < n; i++) { const a = rot + i / n * TAU; g.save(); g.rotate(a); ell(g, 0, -r * 0.55, r * 0.5, r * 0.62); inked(g, col, lw - 1); g.restore(); } };
    pet(100, 6, 0.2, '#F06C9B'); pet(72, 5, 0.6, '#F48AB2'); pet(46, 4, 1.1, '#F7A6C5');
    g.beginPath(); for (let a = 0; a < TAU * 2.2; a += 0.2) { const r = 6 + a * 4.2; g.lineTo(Math.cos(a) * r, Math.sin(a) * r); } g.lineWidth = 4; g.strokeStyle = '#C03A6B'; g.stroke();
    return { top: [0, -100] };
  };
  // the waving cat: a white lucky cat sitting, one paw waving with o.t
  PROP.wavingCat = function (g, o) {
    const t = o.t || 0, lw = LW(), wave = Math.sin(t * 7) * 0.35;
    rr(g, -110, -40, 220, 200, 70); inked(g, '#FFFFFF', lw); ell(g, 0, -110, 110, 96); inked(g, '#FFFFFF', lw);
    for (const sd of [-1, 1]) { g.beginPath(); g.moveTo(sd * 90, -160); g.lineTo(sd * 70, -230); g.lineTo(sd * 30, -190); g.closePath(); inked(g, '#FFFFFF', lw); g.beginPath(); g.moveTo(sd * 78, -170); g.lineTo(sd * 68, -208); g.lineTo(sd * 46, -186); g.closePath(); g.fillStyle = '#F7A6C5'; g.fill(); }
    for (const sd of [-1, 1]) { ell(g, sd * 40, -118, 10, 13); g.fillStyle = INK; g.fill(); }
    g.beginPath(); g.moveTo(-14, -88); g.quadraticCurveTo(-7, -80, 0, -88); g.quadraticCurveTo(7, -80, 14, -88); g.lineWidth = 4; g.strokeStyle = INK; g.stroke(); ell(g, 0, -98, 8, 6); g.fillStyle = '#F06C9B'; g.fill();
    for (const sd of [-1, 1]) for (let i = 0; i < 2; i++) line(g, sd * 56, -96 + i * 14, sd * 100, -104 + i * 22, 3);
    rr(g, -110, -20, 220, 24, 10); inked(g, '#E5534B', 4); ell(g, 0, 16, 22, 22); inked(g, C.gold, 4);
    g.save(); g.translate(80, -30); g.rotate(-0.4 + wave); rr(g, -26, -110, 52, 120, 26); inked(g, '#FFFFFF', lw); g.restore();
    ell(g, -60, 120, 34, 26); inked(g, '#FFFFFF', 4);
  };
  PROP.lemon = function (g, o) {
    const lw = LW(); g.save(); g.rotate(o.rot || -0.2); ell(g, 0, 0, 120, 88); inked(g, C.lemon, lw); g.beginPath(); g.moveTo(112, -10); g.lineTo(140, 0); g.lineTo(112, 12); g.closePath(); inked(g, C.lemon, 4);
    g.beginPath(); g.moveTo(-112, -10); g.lineTo(-136, 0); g.lineTo(-112, 12); g.closePath(); inked(g, C.lemon, 4);
    g.save(); ell(g, 0, 0, 120, 88); g.clip(); g.fillStyle = C.lemonSh; g.beginPath(); g.ellipse(30, 40, 120, 70, 0, 0, TAU); g.fill(); g.restore(); ell(g, 0, 0, 120, 88); inked(g, null, lw);
    ell(g, -50, -38, 26, 10, -0.4); g.fillStyle = 'rgba(255,255,255,0.7)'; g.fill(); g.restore();
    g.save(); g.translate(-60, -84); g.rotate(-0.5); ell(g, 0, 0, 46, 20); inked(g, C.leaf, 4); g.restore();
    if (o.face) { const e = o.face; for (const sd of [-1, 1]) { if (e === 'angry') { line(g, sd * 30 - 14, -30 - (sd > 0 ? 0 : 8), sd * 30 + 14, -30 - (sd > 0 ? 8 : 0), 6); } ell(g, sd * 30, -8, 8, 10); g.fillStyle = INK; g.fill(); }
      g.beginPath(); if (e === 'angry') g.arc(0, 40, 22, 1.15 * Math.PI, 1.85 * Math.PI); else g.arc(0, 14, 22, 0.15 * Math.PI, 0.85 * Math.PI); g.lineWidth = 5; g.strokeStyle = INK; g.stroke(); }
  };
  PROP.tomato = function (g, o) {
    const lw = LW(); ell(g, 0, 0, 120, 104); inked(g, '#E5534B', lw); g.save(); ell(g, 0, 0, 120, 104); g.clip(); g.fillStyle = '#C93E37'; g.beginPath(); g.ellipse(40, 40, 110, 80, 0, 0, TAU); g.fill(); g.restore(); ell(g, 0, 0, 120, 104); inked(g, null, lw);
    ell(g, -50, -40, 24, 12, -0.5); g.fillStyle = 'rgba(255,255,255,0.65)'; g.fill();
    g.beginPath(); for (let i = 0; i < 10; i++) { const a = i / 10 * TAU - Math.PI / 2, r = i % 2 ? 22 : 62; g.lineTo(Math.cos(a) * r, -96 + Math.sin(a) * r * 0.45); } g.closePath(); inked(g, C.leaf, 4); rr(g, -8, -140, 16, 40, 6); inked(g, '#5FA05A', 4);
    if (o.sparkle) GFX.sparkles(g, 0, -10, 170, o.t || 0, 7, '#FFD24A');
  };
  PROP.kettle = function (g, o) {
    const lw = LW(); ell(g, 0, -90, 110, 100); inked(g, '#E37F78', lw); rr(g, -110, -30, 220, 34, 12); inked(g, '#C9645E', 4);
    g.beginPath(); g.moveTo(-96, -110); g.lineTo(-170, -150); g.lineTo(-150, -120); g.lineTo(-90, -70); g.closePath(); inked(g, '#E37F78', 4);
    g.beginPath(); g.arc(0, -170, 60, Math.PI, 0); g.lineWidth = 16; g.strokeStyle = INK; g.stroke(); g.lineWidth = 9; g.strokeStyle = '#3D3F48'; g.stroke(); rr(g, -30, -196, 60, 20, 8); inked(g, '#C9645E', 4);
    return { spout: [-168, -150] };
  };

  // ================================================================ the pictures she forwards (as a phone shows them)
  // the 1998 word-art: rainbow letters with a heavy outline and a drop shadow, each letter bobbing
  function wordArt(g, s, x, y, size, t, k) {
    if (k <= 0) return; g.save(); g.font = `italic 900 ${size}px ${FONT}`; g.textBaseline = 'middle'; g.textAlign = 'left';
    const chars = [...s], ws = chars.map(ch => g.measureText(ch).width), tw = ws.reduce((a, b) => a + b, 0); let px = x - tw / 2;
    const cols = ['#E5534B', '#F5A454', '#F4D44C', '#5FBF6E', '#4FA3E0', '#9B6BD6', '#F06C9B'];
    chars.forEach((ch, i) => { const sc = clamp(k * chars.length * 1.4 - i, 0, 1); if (sc > 0 && ch !== ' ') { const py = y + Math.sin(t * 3 + i * 0.7) * size * 0.06; g.save(); g.translate(px + ws[i] / 2, py); const e = ease.outBack(sc, 2.2); g.scale(e, e); g.rotate(Math.sin(i * 1.3) * 0.08);
      g.lineJoin = 'round'; g.lineWidth = size * 0.2; g.strokeStyle = INK; g.strokeText(ch, -ws[i] / 2 + size * 0.06, size * 0.07); g.strokeText(ch, -ws[i] / 2, 0); g.lineWidth = size * 0.1; g.strokeStyle = '#FFFFFF'; g.strokeText(ch, -ws[i] / 2, 0);
      g.fillStyle = cols[i % cols.length]; g.fillText(ch, -ws[i] / 2, 0); g.restore(); } px += ws[i]; });
    g.restore();
  }
  MUM.wordArt = wordArt;
  // glitter falling: seeded flecks drifting down a rect, twinkling
  function glitter(g, x, y, w, h, t, n, cols) {
    const PG = PV('glitter'); if (PG && !cols) { try { g.save(); PG(g, x + w / 2, y, { w, h, t, n, seed: n }); g.restore(); return; } catch (e) { g.restore(); } }
    const R = FILM.rng('glitter' + n); cols = cols || ['#FFFFFF', '#FFE38A', '#FFC2DA', '#BFE8FF'];
    for (let i = 0; i < n; i++) { const fx = R(), sp = 0.12 + R() * 0.2, ph = R(), sz = 5 + R() * 9, u = (ph + t * sp) % 1, px = x + ((fx * w + Math.sin(t * 1.3 + i) * 18) % w + w) % w, py = y + u * h;
      const tw = 0.5 + 0.5 * Math.sin(t * 6 + i * 2.1); g.save(); g.translate(px, py); g.rotate(t * 2 + i); g.fillStyle = cols[i % cols.length]; g.globalAlpha *= 0.55 + 0.45 * tw;
      if (i % 3 === 0) { g.beginPath(); for (let j = 0; j < 8; j++) { const a = j * Math.PI / 4, r = j % 2 ? sz * 0.35 : sz * 1.2; g.lineTo(Math.cos(a) * r, Math.sin(a) * r); } g.closePath(); g.fill(); } else { g.fillRect(-sz / 2, -sz / 2, sz, sz * 0.6); } g.restore(); }
  }
  MUM.glitter = glitter;
  // MUM.image(g, kind, x, y, w, h, o): a forwarded picture in the rect (top-left x, y); o.t clock, o.text 0..1 the word-art in
  const PIC_TEXT = { rose: ['Good Morning', 'Have a Blessed Day'], cat: ['Good Morning', ''] };
  MUM.image = function (g, kind, x, y, w, h, o) {
    o = o || {}; const t = o.t || 0, s = Math.min(w / 520, h / 520); const KP = SK('mumPic');
    if (KP && kind !== 'video') { const tx = o.text == null ? 1 : clamp(o.text, 0, 1), L = PIC_TEXT[kind];
      const ko = { t }; if (L) { const a = L[0], b = L[1]; ko.top = a.slice(0, Math.round(a.length * clamp(tx * 2, 0, 1))); ko.bottom = b.slice(0, Math.round(b.length * clamp(tx * 2 - 1, 0, 1))); if (!ko.top) ko.top = ' '; if (!ko.bottom) ko.bottom = ' '; }
      g.save(); rr(g, x, y, w, h, 18 * s); g.clip(); try { KP(g, kind, x, y, w, h, ko); } catch (e) { FILM.warn('SETS.mumPic: ' + e.message); } g.restore(); rr(g, x, y, w, h, 18 * s); g.lineWidth = 4; g.strokeStyle = INK; g.stroke(); return; }
    g.save(); rr(g, x, y, w, h, 18 * s); g.clip();
    if (kind === 'rose') {
      const gr = g.createLinearGradient(0, y, 0, y + h); gr.addColorStop(0, '#5B2A86'); gr.addColorStop(0.55, '#C04A9A'); gr.addColorStop(1, '#F7A6C5'); g.fillStyle = gr; g.fillRect(x, y, w, h);
      g.save(); g.globalCompositeOperation = 'screen'; const rg = g.createRadialGradient(x + w / 2, y + h * 0.52, 10, x + w / 2, y + h * 0.52, w * 0.6); rg.addColorStop(0, 'rgba(255,220,240,0.8)'); rg.addColorStop(1, 'rgba(255,220,240,0)'); g.fillStyle = rg; g.fillRect(x, y, w, h); g.restore();
      MUM.prop(g, 'rose', x + w / 2, y + h * 0.36, 1.05 * s, { t });
      glitter(g, x, y, w, h, t, 70);
      wordArt(g, 'Good Morning', x + w / 2, y + h * 0.62, 82 * s, t, o.text == null ? 1 : clamp(o.text * 2, 0, 1));
      wordArt(g, 'Have a Blessed Day', x + w / 2, y + h * 0.85, 58 * s, t, o.text == null ? 1 : clamp(o.text * 2 - 1, 0, 1));
    } else if (kind === 'cat') {
      const gr = g.createLinearGradient(0, y, 0, y + h); gr.addColorStop(0, '#FFD36B'); gr.addColorStop(1, '#F59B54'); g.fillStyle = gr; g.fillRect(x, y, w, h);
      for (let i = 0; i < 12; i++) { g.save(); g.translate(x + w / 2, y + h * 0.55); g.rotate(i / 12 * TAU + t * 0.3); g.beginPath(); g.moveTo(0, 0); g.lineTo(-40 * s, -w); g.lineTo(40 * s, -w); g.closePath(); g.fillStyle = i % 2 ? 'rgba(255,255,255,0.22)' : 'rgba(255,255,255,0.08)'; g.fill(); g.restore(); }
      MUM.prop(g, 'wavingCat', x + w / 2, y + h * 0.66, 1.0 * s, { t });
      glitter(g, x, y, w, h, t, 40, ['#FFFFFF', '#FFF2B0']);
      wordArt(g, 'Good Morning', x + w / 2, y + h * 0.14, 76 * s, t, o.text == null ? 1 : o.text);
    } else if (kind === 'lemon' || kind === 'lemonBad') {
      const bad = kind === 'lemonBad'; const gr = g.createLinearGradient(0, y, 0, y + h); gr.addColorStop(0, bad ? '#5E5A7A' : '#BFE8F2'); gr.addColorStop(1, bad ? '#3E3A55' : '#FFF4C2'); g.fillStyle = gr; g.fillRect(x, y, w, h);
      if (!bad) { g.save(); g.translate(x + w / 2, y + h * 0.55); for (let i = 0; i < 14; i++) { g.save(); g.rotate(i / 14 * TAU + t * 0.25); g.beginPath(); g.moveTo(0, 0); g.lineTo(-30 * s, -w); g.lineTo(30 * s, -w); g.closePath(); g.fillStyle = 'rgba(255,240,170,0.35)'; g.fill(); g.restore(); } g.restore(); }
      else { for (let i = 0; i < 3; i++) { const lx = x + w * (0.2 + i * 0.3), ly = y + h * 0.12; g.save(); g.translate(lx, ly); g.scale(s, s); ell(g, 0, 0, 70, 40); inked(g, '#8A8FA8', 4); g.restore(); } g.save(); g.translate(x + w * 0.75, y + h * 0.3); g.scale(s, s); g.beginPath(); g.moveTo(0, -40); g.lineTo(-24, 20); g.lineTo(6, 20); g.lineTo(-14, 80); g.lineTo(34, 0); g.lineTo(6, 0); g.lineTo(22, -40); g.closePath(); inked(g, '#FFE38A', 4); g.restore(); }
      if (!bad) { g.save(); g.translate(x + w / 2, y + h * 0.33); g.scale(s, s); ell(g, 0, 0, 120, 30); g.lineWidth = 18; g.strokeStyle = INK; g.stroke(); g.lineWidth = 10; g.strokeStyle = '#FFE38A'; g.stroke(); g.restore(); }
      MUM.prop(g, 'lemon', x + w / 2, y + h * 0.6, 1.3 * s, { t, face: bad ? 'angry' : 'happy', rot: Math.sin(t * 1.5) * 0.08 - 0.2 });
      if (!bad) GFX.sparkles(g, x + w / 2, y + h * 0.58, 230 * s, t, 8, '#FFFFFF');
    } else if (kind === 'video') {
      g.fillStyle = '#F2B587'; g.fillRect(x, y, w, h); MUM.image(g, 'rose', x, y, w, h, { t, text: 0 }); g.fillStyle = 'rgba(0,0,0,0.25)'; g.fillRect(x, y, w, h);
      ell(g, x + w / 2, y + h / 2, 70 * s, 70 * s); inked(g, '#FFFFFF', 5); g.beginPath(); g.moveTo(x + w / 2 - 20 * s, y + h / 2 - 34 * s); g.lineTo(x + w / 2 + 36 * s, y + h / 2); g.lineTo(x + w / 2 - 20 * s, y + h / 2 + 34 * s); g.closePath(); g.fillStyle = C.red; g.fill();
    }
    g.restore(); rr(g, x, y, w, h, 18 * s); g.lineWidth = 4; g.strokeStyle = INK; g.stroke();
  };

  // ================================================================ Mum's thread: her messages to you, in order, growing across the video
  MUM.THREAD = [
    { id: 'rose', who: 'mum', img: 'rose', text: 'Good morning!' },
    { id: 'cat', who: 'mum', img: 'cat' },
    { id: 'lemon', who: 'mum', img: 'lemon', forwarded: true, text: 'Warm lemon water cures EVERYTHING' },
    { id: 'callme', who: 'mum', text: 'Call me' },
    { id: 'voice', who: 'mum', voice: '9:00' },
    { id: 'okay', who: 'mum', text: 'OK' },
  ];
  // her messages up to MESSAGE n (1 rose(+cat), 2 the forward, 3 call me, 4 the voice note, 5 okay); the newest at k
  MUM.thread = function (n, k, o) {
    o = o || {}; const ids = { 1: ['rose', 'cat'], 2: ['lemon'], 3: ['callme'], 4: ['voice'], 5: ['okay'] }; let list = [];
    for (let i = 1; i <= Math.min(5, n); i++) list = list.concat(ids[i]);
    if (o.noCat) list = list.filter(x => x !== 'cat');
    const out = list.map(id => Object.assign({}, MUM.THREAD.find(m => m.id === id))); if (out.length && k != null) out[out.length - 1].k = k;
    return out;
  };

  // ================================================================ the phone
  MUM.phone = function (c, mode, o) {
    o = Object.assign({ t: c.t }, o || {}); c.screen(); const g = c.g; let r = null;
    const f = SK('phoneScreen');
    if (f && MUM.phoneHas(mode)) {
      const ko = kitPhoneOpts(mode, o); g.save(); try { r = f(g, Object.assign({}, ko, { mode })); } catch (e) { FILM.warn('SETS.phoneScreen ' + mode + ': ' + e.message); } g.restore();
      // the star on a kept message, beside its bubble (until the kit draws one)
      if (r && r.bubbles && ko._star) ko._star.forEach(([i, k]) => { const b = r.bubbles[i]; if (!b || k <= 0) return; g.save(); g.translate(b.x + b.w + 40 * (o.scale || 1), b.y + b.h / 2); const e = ease.outBack(clamp(k, 0, 1), 2.5); g.scale(e * (o.scale || 1), e * (o.scale || 1)); starShape(g, 0, 0, 44); inked(g, C.gold, 5); g.restore(); });
      c.reset(); return r;
    }
    stoodSet('phone ' + mode + ' (stand-in)');
    if (f) { g.save(); r = f(g, Object.assign({}, o, { mode: 'lock', notes: [], time: '' })); g.restore(); }
    else { if (o.bg !== false) YC.ground(c, 'peach'); r = { screen: { x: (o.x || 960) - 288 * (o.scale || 1), y: (o.y || 540) - 503 * (o.scale || 1), w: 576 * (o.scale || 1), h: 1006 * (o.scale || 1) } }; }
    if (r && r.screen) { const s = r.screen; g.save(); rr(g, s.x, s.y, s.w, s.h, 58 * s.w / 576); g.clip(); g.translate(s.x, s.y); g.scale(s.w / 576, s.h / 1006); try { (SCREEN[mode] || SCREEN.thread)(g, o); } catch (e) { FILM.warn('MUM screen ' + mode + ': ' + e.message); } g.restore(); }
    c.reset(); return r;
  };
  // this video's phone options mapped onto the kit's ("Chat": kind 'forward', react, status, name, dur, t for deleting)
  const kitStar = () => /m\.star/.test(String(SK('phoneScreen'))) || !!(global.SETS && global.SETS.mumPic);
  const fmtS = v => Math.floor(v / 60) + ':' + String(Math.floor(v % 60)).padStart(2, '0');
  function kitPhoneOpts(mode, o) {
    const k = Object.assign({}, o); if (o.sub != null && k.status == null) k.status = o.sub;
    if (mode === 'group' && typeof o.group === 'string') k.name = o.group;
    if (o.avatar === 'son') k.who = ART.resolve('you') || 'hero'; else if (o.avatar === 'unknown') k.avatarColor = '#B3BDCB'; else if (o.avatar === 'mum' || (!o.avatar && (o.contact || 'Mum') === 'Mum')) k.who = 'mum';
    let msgs = (o.messages || []).slice(); const star = [];
    if (o.scrollN) msgs = msgs.slice(0, Math.max(1, msgs.length - Math.floor(o.scrollN)));
    k.messages = msgs.map((m, i) => { const r = Object.assign({}, m); if (m.forwarded) { r.kind = 'forward'; if (r.aspect == null) r.aspect = 0.46; } if (m.heart != null) { r.react = m.heart > 0 ? 'heart' : null; r.reactK = m.heart; } if (m.lit != null) r.progress = m.lit; if (m.star && !kitStar()) star.push([i, m.star]); if (m.who === 'mum') r.who = 'Mum'; return r; });
    if (o.typing && mode === 'thread') k.typing = true;
    if (mode === 'voiceNote' && o.durS != null) { k.dur = fmtS(o.durS); }
    if (mode === 'image') { if (o.contact) k.name = o.contact; if (o.when) k.sub = o.when; const L = PIC_TEXT[o.img || 'rose'], tx = o.imgText == null ? 1 : clamp(o.imgText, 0, 1);
      if (L) { k.top = L[0].slice(0, Math.round(L[0].length * clamp(tx * 2, 0, 1))) || ' '; k.bottom = L[1] ? (L[1].slice(0, Math.round(L[1].length * clamp(tx * 2 - 1, 0, 1))) || ' ') : undefined; } }
    if (mode === 'deleting') { k.t = clamp(o.del || 0, 0, 1) + (o.sent ? clamp(o.sentK == null ? 1 : o.sentK, 0, 1) : 0); k.then = o.sent || 'OK'; delete k.time; }
    if (mode === 'record' && o.k != null && o.k <= 0) k.secs = 0;
    if (mode === 'contact') { if (o.contact) k.name = o.contact; if (o.pressT != null) { k.press = 'call'; k.t = clamp(o.pressT, 0, 1); } else delete k.press; }
    k._star = star; return k;
  }
  const SW = 576, SH = 1006;
  function statusBar(g, o, light) { const col = light ? '#FFFFFF' : INK; text(g, o.time || '', 52, 44, { size: 32, weight: 800, align: 'left', color: col }); for (let i = 0; i < 4; i++) { rr(g, SW - 150 + i * 11, 50 - (10 + i * 6), 7, 10 + i * 6, 2); g.fillStyle = col; g.fill(); } rr(g, SW - 92, 30, 54, 28, 7); g.lineWidth = 3; g.strokeStyle = col; g.stroke(); rr(g, SW - 88, 34, 40, 20, 4); g.fillStyle = col; g.fill(); rr(g, -60 + SW / 2, 18, 120, 38, 19); g.fillStyle = '#121216'; g.fill(); }
  // the chat header: back chevron, avatar, name, a status line (typing… in teal)
  function header(g, o) {
    g.fillStyle = '#FFFFFF'; g.fillRect(0, 0, SW, 210); line(g, 0, 210, SW, 210, 3, '#D9D2C6'); statusBar(g, o);
    line(g, 40, 140, 22, 122, 6); line(g, 22, 122, 40, 104, 6);
    const av = o.avatar || 'mum'; ell(g, 104, 140, 46, 46); inked(g, av === 'unknown' ? '#C9CED3' : av === 'group' ? '#7BAFE1' : av === 'son' ? C.teal : '#EC9547', 4);
    if (av === 'unknown') text(g, '?', 104, 144, { size: 56, weight: 900, color: '#FFFFFF' });
    else if (av === 'group') { for (const [dx, dy] of [[-16, -6], [16, -6], [0, 14]]) { ell(g, 104 + dx, 140 + dy - 6, 12, 12); g.fillStyle = '#FFFFFF'; g.fill(); } }
    else { const S = SK('portrait'); let ok = false; if (S) { try { g.save(); ell(g, 104, 140, 44, 44); g.clip(); S(g, av === 'son' ? (ART.resolve('you') || 'hero') : 'mum', 104, 140, 44, {}); g.restore(); ok = true; } catch (e) { g.restore(); } } if (!ok) text(g, (o.contact || 'M').charAt(0), 104, 144, { size: 52, weight: 900, color: '#FFFFFF' }); ell(g, 104, 140, 46, 46); inked(g, null, 4); }
    const name = o.contact || 'Mum'; text(g, name, 166, o.sub ? 120 : 142, { size: name.length > 9 ? 46 : 56, weight: 900, align: 'left', maxW: SW - 190 });
    if (o.sub) text(g, o.sub, 166, 174, { size: 44, weight: 800, align: 'left', color: o.subColor || (/typing/.test(o.sub) ? C.teal : C.grey), maxW: SW - 190 });
  }
  function inputBar(g, o) { g.fillStyle = '#FFFFFF'; g.fillRect(0, SH - 110, SW, 110); line(g, 0, SH - 110, SW, SH - 110, 3, '#D9D2C6'); rr(g, 24, SH - 88, SW - 150, 66, 33); inked(g, '#F4F0E8', 3); text(g, o.input || 'Message', 56, SH - 55, { size: 40, weight: 700, align: 'left', color: '#A49C90' }); ell(g, SW - 66, SH - 55, 38, 38); inked(g, C.teal, 3); micGlyph(g, SW - 66, SH - 55, 0.8, '#FFFFFF'); }
  function micGlyph(g, x, y, s, col) { g.save(); g.translate(x, y); g.scale(s, s); rr(g, -10, -24, 20, 34, 10); g.fillStyle = col; g.fill(); g.beginPath(); g.arc(0, 0, 18, 0.1 * Math.PI, 0.9 * Math.PI); g.lineWidth = 4; g.strokeStyle = col; g.stroke(); line(g, 0, 18, 0, 28, 4, col); g.restore(); }
  MUM.micGlyph = micGlyph;
  // a waveform of n bars (seeded heights), lit up to `lit` 0..1
  function wave(g, x, y, w, h, n, lit, seed, colOn, colOff) { const R = FILM.rng('wave' + (seed || 0)), bw = w / n; for (let i = 0; i < n; i++) { const bh = h * (0.25 + 0.75 * Math.abs(Math.sin(i * 0.9 + R() * 3))); rr(g, x + i * bw + bw * 0.2, y - bh / 2, bw * 0.6, bh, bw * 0.3); g.fillStyle = (i + 0.5) / n <= lit ? (colOn || C.teal) : (colOff || '#B9C3CA'); g.fill(); } }
  MUM.wave = wave;
  // one message bubble: returns its height. (x, y) its top-left in screen units; m = {who, text, img, forwarded, voice, heart, star}
  function bubbleSize(g, m, o) {
    const size = o.size || 54, maxW = SW - 130; let h = 0, w = 0, rws = [];
    if (m.forwarded) h += 64;
    if (m.who && m.who !== 'mum' && m.who !== 'me' && o.group) h += 54;
    if (m.img) { w = maxW; h += maxW * 0.86 + 16; }
    if (m.voice) { w = maxW; h += 130; }
    if (m.text) { rws = rows(g, m.text, size, 800, maxW - 50); w = Math.max(w, Math.max(...rws.map(r => { g.save(); g.font = `800 ${size}px ${FONT}`; const v = g.measureText(r).width; g.restore(); return v; })) + 56); h += rws.length * size * 1.18 + (m.img || m.voice ? 10 : 30); }
    if (m.typing) { w = 190; h = 110; }
    return { w: Math.max(w, 170), h: h + 18, rws, size };
  }
  function drawBubble(g, m, x, y, b, o) {
    const out = m.who === 'me', t = o.t || 0, fill = out ? C.tealPale : '#FFFFFF';
    rr(g, x, y, b.w, b.h, 30); inked(g, fill, 3.5);
    let yy = y + 14;
    if (m.forwarded) { forwardGlyph(g, x + 40, yy + 26, 0.8); text(g, 'Shared ×999', x + 70, yy + 26, { size: 40, weight: 800, align: 'left', color: C.grey, maxW: b.w - 90 }); yy += 64; }
    if (m.who && m.who !== 'mum' && m.who !== 'me' && o.group) { const NC = { Dad: '#3E6FA6', Sis: '#C0364A', Aunt: '#7B4E9E', Cousin: '#3E8A5A', Mum: '#D9733B' }; text(g, m.who, x + 26, yy + 22, { size: 42, weight: 900, align: 'left', color: NC[m.who] || C.teal }); yy += 54; }
    if (m.img) { const iw = b.w - 28, ih = iw * 0.86; MUM.image(g, m.img, x + 14, yy, iw, ih, { t, text: m.imgText == null ? 1 : m.imgText }); yy += ih + 14; }
    if (m.voice) { const vy = yy + 62; ell(g, x + 70, vy, 44, 44); inked(g, C.teal, 3.5); g.beginPath(); g.moveTo(x + 58, vy - 22); g.lineTo(x + 92, vy); g.lineTo(x + 58, vy + 22); g.closePath(); g.fillStyle = '#FFFFFF'; g.fill(); wave(g, x + 130, vy, b.w - 290, 70, 18, m.lit || 0, 4); text(g, m.voice, x + b.w - 26, vy, { size: 52, weight: 900, align: 'right', color: INK }); yy += 130; }
    if (m.text) { b.rws.forEach((r, i) => text(g, r, x + 28, yy + b.size * 0.62 + i * b.size * 1.18, { size: b.size, weight: 800, align: 'left' })); }
    if (m.typing) { for (let i = 0; i < 3; i++) { const p = 0.5 + 0.5 * Math.sin(t * 7 - i * 0.9); ell(g, x + 55 + i * 40, y + b.h / 2 - 8 * p, 13 + 3 * p, 13 + 3 * p); g.fillStyle = `rgba(58,133,148,${0.45 + 0.55 * p})`; g.fill(); } }
    if (m.heart) { const hk = clamp(m.heart, 0, 1); if (hk > 0) { g.save(); g.translate(x + b.w - 30, y + b.h - 6); const e = ease.outBack(hk, 2.5); g.scale(e, e); ell(g, 0, 0, 40, 40); inked(g, '#FFFFFF', 3.5); GFX.heart(g, 0, 2, 0.42, '#E5534B'); g.restore(); } }
    if (m.star) { const sk = clamp(m.star, 0, 1); if (sk > 0) { g.save(); g.translate(x + b.w + 30, y + b.h / 2); const e = ease.outBack(sk, 2.5); g.scale(e, e); starShape(g, 0, 0, 36); inked(g, C.gold, 4); g.restore(); } }
  }
  function starShape(g, x, y, r) { g.beginPath(); for (let i = 0; i < 10; i++) { const a = -Math.PI / 2 + i * Math.PI / 5, rr2 = i % 2 ? r * 0.45 : r; g.lineTo(x + Math.cos(a) * rr2, y + Math.sin(a) * rr2); } g.closePath(); }
  MUM.starShape = starShape;
  function forwardGlyph(g, x, y, s) { g.save(); g.translate(x, y); g.scale(s, s); g.beginPath(); g.moveTo(-18, 14); g.quadraticCurveTo(-16, -8, 10, -8); g.lineWidth = 6; g.strokeStyle = C.grey; g.lineCap = 'round'; g.stroke(); g.beginPath(); g.moveTo(4, -20); g.lineTo(20, -8); g.lineTo(4, 4); g.closePath(); g.fillStyle = C.grey; g.fill(); g.restore(); }
  MUM.forwardGlyph = forwardGlyph;
  // the messages stacked up from the input bar; the newest (k < 1) slides up; o.scroll lifts the whole list (px) to show older ones
  function stack(g, msgs, o, top, bottom) {
    const lay = msgs.map(m => bubbleSize(g, m, o)); let y = bottom - 20 + (o.scroll || 0);
    const pos = []; for (let i = msgs.length - 1; i >= 0; i--) { const k = msgs[i].k == null ? 1 : clamp(msgs[i].k, 0, 1); y -= (lay[i].h + 24) * (i === msgs.length - 1 ? ease.outCubic(k) : 1); pos[i] = y; }
    g.save(); g.beginPath(); g.rect(0, top, SW, bottom - top); g.clip();
    msgs.forEach((m, i) => { const k = m.k == null ? 1 : clamp(m.k, 0, 1); if (k <= 0 || pos[i] + lay[i].h < top - 10 || pos[i] > bottom) return; const b = lay[i], x = m.who === 'me' ? SW - 24 - b.w : 24;
      g.save(); g.globalAlpha *= clamp(k * 3, 0, 1); const sc = 0.8 + 0.2 * ease.outBack(k, 2); g.translate(x + (m.who === 'me' ? b.w : 0), pos[i] + b.h); g.scale(sc, sc); g.translate(-(x + (m.who === 'me' ? b.w : 0)), -(pos[i] + b.h)); drawBubble(g, m, x, pos[i], b, o); g.restore(); });
    g.restore(); return pos;
  }
  const SCREEN = {};
  SCREEN.thread = function (g, o) {
    g.fillStyle = C.paper; g.fillRect(0, 0, SW, SH); for (let i = 0; i < 14; i++) for (let j = 0; j < 9; j++) { ell(g, 30 + j * 66 + (i % 2) * 33, 240 + i * 60, 4, 4); g.fillStyle = 'rgba(200,180,150,0.25)'; g.fill(); }
    const msgs = (o.messages || []).slice(); if (o.typing) msgs.push({ who: 'mum', typing: true, k: o.typingK });
    stack(g, msgs, o, 210, SH - 110);
    header(g, Object.assign({ sub: o.typing ? 'typing…' : (o.sub == null ? 'online' : o.sub) }, o)); inputBar(g, o);
  };
  SCREEN.typing = (g, o) => SCREEN.thread(g, Object.assign({ typing: true }, o));
  SCREEN.group = (g, o) => SCREEN.thread(g, Object.assign({ contact: o.group || 'Family', avatar: 'group', sub: o.members || 'Mum, Dad, Sis, Aunt, Cousin', group: true }, o));
  SCREEN.voiceNote = function (g, o) {
    g.fillStyle = C.paper; g.fillRect(0, 0, SW, SH); header(g, Object.assign({ sub: 'voice message' }, o));
    const cy = 470, p = clamp(o.progress || 0, 0, 1), dur = o.durS || 540, cur = Math.round(p * dur);
    rr(g, 30, 270, SW - 60, 420, 40); inked(g, '#FFFFFF', 4);
    ell(g, 110, cy - 90, 56, 56); inked(g, C.teal, 4); if (o.playing === false) { g.beginPath(); g.moveTo(96, cy - 118); g.lineTo(134, cy - 90); g.lineTo(96, cy - 62); g.closePath(); g.fillStyle = '#FFFFFF'; g.fill(); } else { rr(g, 92, cy - 114, 13, 48, 4); g.fillStyle = '#FFFFFF'; g.fill(); rr(g, 116, cy - 114, 13, 48, 4); g.fill(); }
    text(g, 'Mum', 190, cy - 110, { size: 52, weight: 900, align: 'left' }); text(g, 'voice note', 190, cy - 62, { size: 40, weight: 800, align: 'left', color: C.grey });
    wave(g, 60, cy + 40, SW - 120, 110, 26, p, 9, C.teal);
    rr(g, 60, cy + 130, SW - 120, 16, 8); g.fillStyle = '#E3E8EC'; g.fill(); rr(g, 60, cy + 130, (SW - 120) * p, 16, 8); g.fillStyle = C.teal; g.fill(); ell(g, 60 + (SW - 120) * p, cy + 138, 20, 20); inked(g, C.teal, 3);
    const fmt = v => Math.floor(v / 60) + ':' + String(Math.floor(v % 60)).padStart(2, '0');
    text(g, fmt(cur), 60, cy + 200, { size: 56, weight: 900, align: 'left', color: C.teal }); text(g, fmt(dur), SW - 60, cy + 200, { size: 56, weight: 900, align: 'right', color: C.grey });
    if (o.mark) { const a = clamp(o.mark[0], 0, 1), b = clamp(o.mark[1], 0, 1), k = clamp(o.markK == null ? 1 : o.markK, 0, 1); g.save(); g.globalAlpha *= k; rr(g, 60 + (SW - 120) * a - 4, cy - 30, (SW - 120) * (b - a) + 8, 150, 14); g.lineWidth = 7; g.strokeStyle = C.red; g.stroke(); if (o.markLabel) text(g, o.markLabel, 60 + (SW - 120) * (a + b) / 2, cy - 60, { size: 50, weight: 900, color: C.red }); g.restore(); }
    if (o.star) { const sk = clamp(o.star, 0, 1); if (sk > 0) { g.save(); g.translate(SW - 90, 330); g.scale(ease.outBack(sk, 2.5), ease.outBack(sk, 2.5)); starShape(g, 0, 0, 46); inked(g, C.gold, 4); g.restore(); } }
    inputBar(g, o);
  };
  SCREEN.welcome = function (g, o) {
    const gr = g.createLinearGradient(0, 0, 0, SH); gr.addColorStop(0, '#FFF4E3'); gr.addColorStop(1, '#BFE3E0'); g.fillStyle = gr; g.fillRect(0, 0, SW, SH); statusBar(g, o);
    const k = clamp(o.k == null ? 1 : o.k, 0, 1), t = o.t || 0; g.save(); g.translate(SW / 2, 360); const e = 0.5 + 0.5 * ease.outBack(k, 2); g.scale(e, e);
    rr(g, -130, -110, 260, 200, 60); inked(g, C.teal, 6); g.beginPath(); g.moveTo(-70, 80); g.lineTo(-110, 140); g.lineTo(-10, 90); g.closePath(); inked(g, C.teal, 6); for (let i = -1; i <= 1; i++) { ell(g, i * 60, -10, 18, 18); g.fillStyle = '#FFFFFF'; g.fill(); } g.restore();
    text(g, 'Welcome!', SW / 2, 620, { size: 92, weight: 900, color: INK }); text(g, 'Chat', SW / 2, 710, { size: 56, weight: 800, color: C.teal });
    rr(g, 70, SH - 220, SW - 140, 110, 55); inked(g, C.teal, 5); text(g, 'Start', SW / 2, SH - 164, { size: 60, weight: 900, color: '#FFFFFF' });
    GFX.sparkles(g, SW / 2, 360, 200, t, 6, C.gold);
  };
  // Mum's own screen: her chat with you, a long draft in the input field deleting itself letter by letter (o.del 0..1), then o.sent
  SCREEN.deleting = function (g, o) {
    g.fillStyle = C.paper; g.fillRect(0, 0, SW, SH); header(g, Object.assign({ contact: o.contact || 'My Son', avatar: 'son', sub: o.sub || 'online' }, o));
    const draft = o.draft || 'My dear son, I was thinking about you all day. I am so proud of you. Are you eating well? I miss your voice. I love you.';
    const n = Math.round(draft.length * (1 - clamp(o.del || 0, 0, 1))), shown = draft.slice(0, n), caret = Math.floor((o.t || 0) * 2.4) % 2 === 0;
    const rs = rows(g, shown + (caret ? '|' : ' '), 50, 800, SW - 110), bh = Math.max(110, rs.length * 58 + 50), by = SH - 40 - bh;
    if (o.sent) stack(g, [{ who: 'me', text: o.sent, k: o.sentK }], o, 210, by - 10);
    rr(g, 20, by, SW - 40, bh, 34); inked(g, '#FFFFFF', 4); rs.forEach((r, i) => text(g, r, 52, by + 50 + i * 58, { size: 50, weight: 800, align: 'left' }));
    if (o.finger) { const fk = clamp(o.finger, 0, 1); g.save(); g.translate(SW - 80, by + bh + 20 - 40 * Math.abs(Math.sin((o.t || 0) * 12)) * fk); g.globalAlpha *= fk; rr(g, -26, -10, 52, 160, 26); inked(g, '#FCEBCB', 4); g.restore(); }
  };
  // your own screen recording a voice note: the red mic held, a timer, the waveform growing
  SCREEN.record = function (g, o) {
    SCREEN.thread(g, Object.assign({}, o, { messages: o.messages || [] }));
    const k = clamp(o.k == null ? 1 : o.k, 0, 1), secs = o.secs || 0, t = o.t || 0; if (k <= 0) return;
    g.save(); g.globalAlpha *= clamp(k * 3, 0, 1); g.fillStyle = '#FFFFFF'; g.fillRect(0, SH - 230, SW, 230); line(g, 0, SH - 230, SW, SH - 230, 3, '#D9D2C6');
    ell(g, 70, SH - 168, 14, 14); g.fillStyle = Math.floor(t * 2) % 2 ? C.red : '#F29A92'; g.fill();
    text(g, '0:' + String(Math.floor(secs)).padStart(2, '0'), 100, SH - 166, { size: 56, weight: 900, align: 'left', color: C.red });
    wave(g, 230, SH - 166, SW - 270, 70, 14, clamp(secs / 12, 0, 1), 3, C.red, '#F3D4CF');
    const pr = 1 + 0.08 * Math.sin(t * 9); ell(g, SW / 2, SH - 70, 52 * pr, 52 * pr); inked(g, C.red, 4); micGlyph(g, SW / 2, SH - 70, 1.1, '#FFFFFF'); g.restore();
  };

  // a picture opened full screen: the sender at the top, the picture filling the width
  SCREEN.image = function (g, o) {
    g.fillStyle = '#1E1F26'; g.fillRect(0, 0, SW, SH); statusBar(g, o, true);
    line(g, 40, 140, 22, 122, 6, '#FFFFFF'); line(g, 22, 122, 40, 104, 6, '#FFFFFF');
    text(g, o.contact || 'Mum', 80, 122, { size: 56, weight: 900, align: 'left', color: '#FFFFFF' }); text(g, o.when || 'today, 6:00', 80, 174, { size: 40, weight: 700, align: 'left', color: 'rgba(255,255,255,0.75)' });
    MUM.image(g, o.img || 'rose', 10, 230, SW - 20, 690, { t: o.t, text: o.imgText == null ? 1 : o.imgText });
  };
  SCREEN.contact = function (g, o) {
    g.fillStyle = '#FBF4E8'; g.fillRect(0, 0, SW, SH); statusBar(g, o);
    ell(g, SW / 2, 300, 120, 120); inked(g, '#EC9547', 5); const S = SK('portrait'); if (S) { try { g.save(); ell(g, SW / 2, 300, 116, 116); g.clip(); S(g, 'mum', SW / 2, 300, 116, {}); g.restore(); } catch (e) { g.restore(); } } ell(g, SW / 2, 300, 120, 120); inked(g, null, 5);
    text(g, o.contact || 'Mum', SW / 2, 490, { size: 84, weight: 900 }); text(g, 'mobile', SW / 2, 560, { size: 44, weight: 700, color: C.grey });
    const press = clamp(o.press || 0, 0, 1); ell(g, SW / 2, 760, 96 - 8 * press, 96 - 8 * press); inked(g, press > 0.5 ? '#4676C0' : '#5B8FD9', 5);
    g.save(); g.translate(SW / 2, 760); g.rotate(-0.6); GFX.rr(g, -16, -46, 32, 92, 14); g.fillStyle = '#FFFFFF'; g.fill(); GFX.rr(g, -30, -50, 60, 26, 12); g.fill(); GFX.rr(g, -30, 24, 60, 26, 12); g.fill(); g.restore();
    text(g, 'Call', SW / 2, 900, { size: 52, weight: 900, color: '#4676C0' });
  };
  MUM.SCREEN = SCREEN;
  // one of her pictures filling the whole frame (screen space): the picture is the point
  MUM.picFull = function (c, kind, o) {
    c.screen(); const g = c.g, t = (o && o.t) || 0;
    const bg = FILM.cache('mum|picbg|' + kind, q => { q.filter = 'blur(26px)'; MUM.image(q, kind, -80, -80, 2080, 1240, { t: 0, text: 0 }); q.filter = 'none'; q.fillStyle = 'rgba(40,20,40,0.22)'; q.fillRect(0, 0, 1920, 1080); });
    g.drawImage(bg, 0, 0);
    g.save(); g.translate(960, 545); g.rotate(o && o.rot != null ? o.rot : -0.015); GFX.rr(g, -505 + 14, -505 + 18, 1010, 1010, 30); g.fillStyle = 'rgba(40,20,30,0.3)'; g.fill(); GFX.rr(g, -505, -505, 1010, 1010, 30); GFX.inked(g, '#FFFFFF', 7);
    MUM.image(g, kind, -480, -480, 960, 960, o); g.restore(); c.reset();
  };
  // the SENT TO list beside Mum's phone: rows popping in with a tick or a question mark (k per row)
  MUM.sentList = function (g, x, y, s, items, ks) {
    g.save(); g.translate(x, y); g.scale(s, s); const w = 640, h = 140 + items.length * 130;
    const k0 = clamp(ks[0] * 3, 0, 1); g.globalAlpha *= k0;
    body(g, w, h, { band: C.teal, bandH: 120, title: 'SENT TO', titleSize: 68 });
    items.forEach((it, i) => { const k = clamp(ks[i] || 0, 0, 1); if (k <= 0) return; const yy = -h / 2 + 120 + 70 + i * 130; g.save(); g.globalAlpha *= clamp(k * 3, 0, 1); g.translate(40 * (1 - ease.outCubic(k)), 0);
      text(g, it.label, -w / 2 + 50, yy, { size: it.size || 58, weight: 900, align: 'left', maxW: w - 190 });
      const bx = w / 2 - 70, e = ease.outBack(clamp(k * 1.4 - 0.3, 0, 1), 2.4); g.save(); g.translate(bx, yy); g.scale(e, e); ell(g, 0, 0, 40, 40); inked(g, it.q ? '#F4BF54' : C.teal, 4);
      if (it.q) text(g, '?', 0, 4, { size: 58, weight: 900, color: '#FFFFFF' }); else { g.beginPath(); g.moveTo(-18, 2); g.lineTo(-5, 16); g.lineTo(19, -12); g.lineWidth = 9; g.strokeStyle = '#FFFFFF'; g.lineCap = 'round'; g.lineJoin = 'round'; g.stroke(); }
      g.restore(); g.restore(); });
    g.restore();
  };

  // ================================================================ cards
  MUM.card = function (c, name, o) { return MUM.raw(c.g, name, Object.assign({}, o || {}), c.t); };
  MUM.raw = function (g, name, o, time) {
    const f = SK(name); g.save(); let r = null, done = false;
    if (f && !(o.standIn)) { try { const ko = Object.assign({}, o, { time: o.time == null ? time : o.time }); if (KIT_ARGS[name]) KIT_ARGS[name](ko); r = f(g, ko) || null; done = true; } catch (e) { FILM.warn('SETS.' + name + ': ' + e.message); } }
    if (!done && F[name]) { stoodSet('card ' + name); try { r = F[name](g, Object.assign({ time }, o)) || null; } catch (e) { FILM.warn('MUM.F.' + name + ': ' + e.message); } }
    else if (!done) { try { r = YC.raw(g, name, o, time); } catch (e) { } }
    g.restore(); return r;
  };
  // this video's card options mapped onto the kit's
  const KIT_ARGS = {
    forwardCard: o => { o.img = o.kind === 'destroy' ? 'lemonBad' : (o.img || 'lemon'); if (o.kind === 'destroy' && o.text == null) { o.text = 'Lemon water DESTROYS your stomach!'; o.sub = ''; } o.crossed = o.strike; o.tag = o.label; delete o.label; },
    bossBar: o => { if (o.right != null) o.sub = o.right; },
    notebook: o => { if (o.lines) o.steps = o.lines; if (o.page != null) o.t = o.page; },
    breathMeter: o => { if (o.sub == null) o.sub = 'BREATHS TAKEN: 0'; },
    chainCard: o => { if (o.sent == null) o.sent = 0; },
  };
  const F = MUM.F = {};
  function enter(g, o) {
    const k = o.k == null ? 1 : o.k; if (k <= 0 || k >= 2) return false;
    const kin = clamp(k, 0, 1), kout = clamp(k - 1, 0, 1), e = kin >= 1 ? 1 : 0.35 + 0.65 * ease.outBack(kin, 1.8);
    g.translate(o.x == null ? 960 : o.x, (o.y == null ? 540 : o.y) - 50 * kout); if (o.rot) g.rotate(o.rot);
    const s = (o.scale || 1) * e; g.scale(s, s); g.globalAlpha *= clamp(kin * 4, 0, 1) * (1 - kout); return true;
  }
  const body = (g, w, h, o) => YC.body(g, w, h, o);
  // ---- MESSAGE n: a chat bubble with MESSAGE and a round number badge; o.alarm: red, with two spinning beacons
  F.messageCard = function (g, o) {
    if (!enter(g, o)) return; const t = o.time || 0, n = o.n || 1, al = !!o.alarm, w = 820, h = 300;
    if (al) for (const sd of [-1, 1]) { const bx = sd * (w / 2 - 110), by = -h / 2 - 40; g.save(); g.translate(bx, by); const a = t * 9 + (sd > 0 ? 1.6 : 0);
      g.save(); g.globalCompositeOperation = 'lighter'; g.globalAlpha *= 0.4; for (const da of [0, Math.PI]) { g.beginPath(); g.moveTo(0, 0); g.arc(0, 0, 360, a + da - 0.28, a + da + 0.28); g.closePath(); g.fillStyle = '#FF5A4A'; g.fill(); } g.restore();
      rr(g, -50, 10, 100, 40, 10); inked(g, '#3D3F48', 4); g.beginPath(); g.arc(0, 12, 46, Math.PI, 0); g.closePath(); inked(g, '#FF5A4A', 4); ell(g, -14, -8, 10, 14); g.fillStyle = 'rgba(255,255,255,0.7)'; g.fill(); g.restore(); }
    rr(g, -w / 2 + 12, -h / 2 + 16, w, h, 90); g.fillStyle = 'rgba(70,32,16,0.22)'; g.fill();
    g.beginPath(); g.roundRect(-w / 2, -h / 2, w, h, 90); g.moveTo(-w / 2 + 120, h / 2 - 4); g.lineTo(-w / 2 + 70, h / 2 + 80); g.lineTo(-w / 2 + 210, h / 2 - 4); inked(g, al ? '#FFD9D4' : '#FFFFFF', LW() + 2);
    g.beginPath(); g.moveTo(-w / 2 + 126, h / 2 - 3); g.lineTo(-w / 2 + 204, h / 2 - 3); g.lineWidth = 9; g.strokeStyle = al ? '#FFD9D4' : '#FFFFFF'; g.stroke();
    text(g, 'MESSAGE', -70, 6, { size: 120, weight: 900, color: al ? C.red : INK, letter: 4 });
    const bk = o.badgeK == null ? 1 : clamp(o.badgeK, 0, 1); if (bk > 0) { g.save(); g.translate(w / 2 - 40, -h / 2 + 20); const e = 0.35 + 0.65 * ease.outBack(bk, 2.6); g.scale(e, e); ell(g, 0, 0, 110, 110); inked(g, al ? C.red : C.teal, LW() + 2); text(g, String(n), 0, 8, { size: 150, weight: 900, color: '#FFFFFF' }); g.restore(); }
  };
  // ---- the forward: FORWARDED band, the picture, last week's crossed out (o.strike 0..1); o.label a tag above (LAST WEEK)
  F.forwardCard = function (g, o) {
    if (!enter(g, o)) return; const t = o.time || 0, w = 640, h = 720, bad = o.kind === 'destroy';
    body(g, w, h, { band: bad ? '#6B6E86' : C.teal, bandH: 110 }); forwardGlyph(g, -w / 2 + 70, -h / 2 + 56, 1.8); text(g, 'FORWARDED', 30, -h / 2 + 58, { size: 68, weight: 900, color: '#FFFFFF', letter: 3 });
    MUM.image(g, bad ? 'lemonBad' : 'lemon', -w / 2 + 40, -h / 2 + 140, w - 80, h - 180, { t });
    if (o.label) { rr(g, -200, -h / 2 - 120, 400, 96, 48); inked(g, bad ? '#E3E3EA' : '#FFF0C2', 5); text(g, o.label, 0, -h / 2 - 70, { size: 60, weight: 900 }); }
    const sk = clamp(o.strike || 0, 0, 1); if (sk > 0) { g.save(); g.globalAlpha *= 0.8 * sk; g.fillStyle = '#F7F3EA'; rr(g, -w / 2, -h / 2, w, h, 36); g.fill(); g.restore(); g.save(); g.lineCap = 'round'; for (const sd of [-1, 1]) { const u = clamp(sk * 2 - (sd > 0 ? 0 : 1), 0, 1); if (u <= 0) continue; g.beginPath(); g.moveTo(-sd * w * 0.4, -h * 0.38); g.lineTo(-sd * w * 0.4 + sd * w * 0.8 * u, -h * 0.38 + h * 0.76 * u); g.lineWidth = 40; g.strokeStyle = INK; g.stroke(); g.lineWidth = 28; g.strokeStyle = C.red; g.stroke(); } g.restore(); }
  };
  // ---- the chain letter: the forward's bottom line on a dark card, a little black cat with yellow eyes
  F.chainCard = function (g, o) {
    if (!enter(g, o)) return; const t = o.time || 0, w = 1040, h = 560;
    rr(g, -w / 2 + 14, -h / 2 + 18, w, h, 36); g.fillStyle = 'rgba(30,20,40,0.3)'; g.fill(); rr(g, -w / 2, -h / 2, w, h, 36); inked(g, '#2E2A3C', LW() + 2);
    rr(g, -w / 2 + 20, -h / 2 + 20, w - 40, h - 40, 26); g.lineWidth = 4; g.strokeStyle = '#E5534B'; g.setLineDash([18, 14]); g.stroke(); g.setLineDash([]);
    text(g, 'SEND THIS TO', -110, -h / 2 + 120, { size: 64, weight: 900, color: '#FFFFFF' }); text(g, '10 PEOPLE', -110, -h / 2 + 220, { size: 110, weight: 900, color: '#FFE38A' });
    text(g, 'or BAD LUCK', -110, -h / 2 + 340, { size: 76, weight: 900, color: '#FF7A6E' }); const k2 = clamp(o.luck == null ? 1 : o.luck, 0, 1);
    g.save(); g.translate(w / 2 - 190, h / 2 - 60); const bob = Math.sin(t * 3) * 6; g.translate(0, bob);
    rr(g, -80, -170, 160, 170, 70); inked(g, '#232028', LW()); ell(g, 0, -210, 80, 70); inked(g, '#232028', LW()); for (const sd of [-1, 1]) { g.beginPath(); g.moveTo(sd * 70, -240); g.lineTo(sd * 60, -300); g.lineTo(sd * 22, -268); g.closePath(); inked(g, '#232028', LW()); ell(g, sd * 30, -214, 16, 18 * (0.2 + 0.8 * k2)); g.fillStyle = '#FFE14A'; g.fill(); ell(g, sd * 30, -214, 4, 12 * k2); g.fillStyle = INK; g.fill(); }
    g.beginPath(); g.moveTo(70, -30); g.quadraticCurveTo(170, -20 + Math.sin(t * 4) * 20, 150, -150); g.lineWidth = 26; g.strokeStyle = INK; g.stroke(); g.lineWidth = 16; g.strokeStyle = '#232028'; g.stroke(); g.restore();
  };
  // ---- the heart monitor: a green trace racing across, BPM climbing, a LIVE scoreboard
  F.heartMonitor = function (g, o) {
    if (!enter(g, o)) return; const t = o.time || 0, w = 1200, h = 640, bpm = Math.round(o.bpm || 90);
    rr(g, -w / 2 + 14, -h / 2 + 18, w, h, 40); g.fillStyle = 'rgba(30,20,40,0.3)'; g.fill(); rr(g, -w / 2, -h / 2, w, h, 40); inked(g, '#3D3F48', LW() + 2); rr(g, -w / 2 + 30, -h / 2 + 30, w - 360, h - 60, 24); inked(g, '#16222A', 4);
    g.save(); rr(g, -w / 2 + 30, -h / 2 + 30, w - 360, h - 60, 24); g.clip(); g.strokeStyle = 'rgba(90,200,140,0.18)'; g.lineWidth = 2; for (let x = -w / 2 + 30; x < w / 2; x += 60) line(g, x, -h / 2, x, h / 2, 2, 'rgba(90,200,140,0.15)');
    const speed = bpm / 60, x0 = -w / 2 + 30, ww = w - 360; g.beginPath(); for (let i = 0; i <= 200; i++) { const u = i / 200, ph = (u * 3 * speed / 1.5 - t * speed) % 1, p = ph < 0 ? ph + 1 : ph; const v = p > 0.4 && p < 0.44 ? -1 : p >= 0.44 && p < 0.48 ? 0.7 : p >= 0.48 && p < 0.52 ? -0.2 : 0; g.lineTo(x0 + u * ww, v * 190 + 20); } g.lineWidth = 8; g.strokeStyle = '#5CE08A'; g.lineJoin = 'round'; g.stroke(); g.restore();
    const sx = w / 2 - 165; rr(g, sx - 140, -h / 2 + 30, 280, h - 60, 24); inked(g, '#16222A', 4); text(g, 'BPM', sx, -h / 2 + 100, { size: 56, weight: 900, color: '#5CE08A' }); text(g, String(bpm), sx, -10, { size: 130, weight: 900, color: '#5CE08A' });
    const pulse = 0.5 + 0.5 * Math.sin(t * speed * TAU); GFX.heart(g, sx, h / 2 - 120, 0.9 + 0.2 * pulse, '#E5534B');
    if (o.live !== false) { rr(g, -w / 2 + 60, -h / 2 - 50, 200, 90, 20); inked(g, C.red, 5); ell(g, -w / 2 + 100, -h / 2 - 5, 12, 12); g.fillStyle = '#FFFFFF'; g.fill(); text(g, 'LIVE', -w / 2 + 180, -h / 2 - 3, { size: 52, weight: 900, color: '#FFFFFF' }); }
  };
  // ---- a thought bubble with an icon (thermometer, a house on fire, a calendar, two gossiping heads); o.tail [x, y] relative, the small puffs
  F.thoughtBubble = function (g, o) {
    if (!enter(g, o)) return; const t = o.time || 0, r = 210;
    if (o.tail) { const [tx, ty] = o.tail; for (let i = 1; i <= 3; i++) { const u = i / 4; ell(g, tx * u * 1.1, ty * u * 1.1, 34 - i * 7, 30 - i * 6); inked(g, '#FFFFFF', 4); } }
    g.beginPath(); for (let i = 0; i < 11; i++) { const a = i / 11 * TAU, px = Math.cos(a) * r * 1.08, py = Math.sin(a) * r * 0.86; g.moveTo(px + 70, py); g.arc(px, py, 70, 0, TAU); } g.fillStyle = '#FFFFFF'; g.lineWidth = LW() + 1; g.strokeStyle = INK; g.stroke(); g.fill();
    ell(g, 0, 0, r * 1.08, r * 0.86); g.fill();
    ICON[o.icon || 'thermometer'](g, 0, 0, 1.15, t);
  };
  const ICON = {};
  ICON.thermometer = (g, x, y, s, t) => { g.save(); g.translate(x, y); g.scale(s, s); g.rotate(0.3); rr(g, -22, -110, 44, 170, 22); inked(g, '#FFFFFF', 5); ell(g, 0, 80, 40, 40); inked(g, C.red, 5); rr(g, -10, -60 - 20 * Math.sin(t * 4), 20, 150 + 20 * Math.sin(t * 4), 10); g.fillStyle = C.red; g.fill(); for (let i = 0; i < 4; i++) line(g, 10, -80 + i * 30, 22, -80 + i * 30, 3); g.restore(); ell(g, x + 90 * s, y - 70 * s, 14, 20); inked(g, '#8FD3F0', 3); };
  ICON.fire = (g, x, y, s, t) => { g.save(); g.translate(x, y + 40 * s); g.scale(s * 0.6, s * 0.6); GFX.house(g, 0, 60, 0.9); for (let i = 0; i < 3; i++) { const fx = -110 + i * 110, fl = Math.sin(t * 12 + i * 2) * 10; g.beginPath(); g.moveTo(fx - 50, -220); g.quadraticCurveTo(fx - 60, -320 + fl, fx, -400 + fl); g.quadraticCurveTo(fx + 60, -320 - fl, fx + 50, -220); g.closePath(); inked(g, '#F5A454', 5); g.beginPath(); g.moveTo(fx - 22, -230); g.quadraticCurveTo(fx - 24, -290, fx, -330 + fl); g.quadraticCurveTo(fx + 24, -290, fx + 22, -230); g.closePath(); g.fillStyle = '#FFE14A'; g.fill(); } g.restore(); };
  ICON.calendar = (g, x, y, s, t) => { g.save(); g.translate(x, y); g.scale(s, s); rr(g, -110, -100, 220, 200, 18); inked(g, '#FFFFFF', 5); rr(g, -110, -100, 220, 56, 18); inked(g, C.red, 5); for (const sd of [-1, 1]) { rr(g, sd * 50 - 8, -124, 16, 44, 8); inked(g, '#9AA0A6', 4); } for (let i = 0; i < 3; i++) for (let j = 0; j < 4; j++) { rr(g, -90 + j * 46, -30 + i * 40, 34, 28, 6); g.fillStyle = '#E3E8EC'; g.fill(); } g.lineWidth = 9; g.strokeStyle = C.red; g.beginPath(); g.arc(22, 22, 30, 0, TAU); g.stroke(); text(g, '?', 22, 26, { size: 52, weight: 900, color: C.red }); g.restore(); };
  ICON.gossip = (g, x, y, s, t) => { g.save(); g.translate(x, y); g.scale(s, s); for (const sd of [-1, 1]) { ell(g, sd * 70, 20, 56, 56); inked(g, sd < 0 ? '#F2B587' : '#E8B48E', 5); for (const e of [-1, 1]) { ell(g, sd * 70 + e * 18 + sd * 12, 10, 6, 8); g.fillStyle = INK; g.fill(); } g.beginPath(); g.moveTo(sd * 70 + sd * 6 - 12, 44); g.quadraticCurveTo(sd * 70 + sd * 6, 52, sd * 70 + sd * 6 + 12, 40); g.lineWidth = 4; g.strokeStyle = INK; g.stroke(); rr(g, sd * 70 - 50, 80, 100, 60, 30); inked(g, sd < 0 ? '#7BAFE1' : '#E37F78', 5); } g.save(); g.lineCap = 'round'; for (let i = 0; i < 3; i++) { const u = ((t * 1.6) + i / 3) % 1; g.globalAlpha = 1 - u; g.beginPath(); g.arc(-10 + u * 20, -50, 10 + u * 14, -0.9 + Math.PI / 2 * 0, 0.9); g.lineWidth = 5; g.strokeStyle = INK; g.stroke(); } g.restore(); g.restore(); };
  ICON.cake = (g, x, y, s, t) => { g.save(); g.translate(x, y); g.scale(s, s); rr(g, -120, 20, 240, 90, 14); inked(g, '#FFF4E3', 5); rr(g, -90, -60, 180, 84, 14); inked(g, '#FFE3E8', 5); rr(g, -60, -130, 120, 74, 12); inked(g, '#FFF4E3', 5); for (const [px, py] of [[-90, 40], [-30, 50], [30, 40], [90, 50]]) { ell(g, px, py, 12, 12); g.fillStyle = '#F06C9B'; g.fill(); } for (const sd of [-1, 1]) { ell(g, sd * 14, -160, 13, 22); inked(g, '#FFFFFF', 4); ell(g, sd * 14, -188, 14, 14); inked(g, '#FCEBCB', 4); } g.restore(); };
  ICON.car = (g, x, y, s, t) => { g.save(); g.translate(x, y); g.scale(s, s); g.beginPath(); g.moveTo(-160, 40); g.lineTo(-160, -10); g.lineTo(-100, -20); g.lineTo(-60, -80); g.lineTo(60, -80); g.lineTo(110, -20); g.lineTo(160, -10); g.lineTo(160, 40); g.closePath(); inked(g, '#4FA3E0', 5); g.beginPath(); g.moveTo(-48, -70); g.lineTo(-84, -22); g.lineTo(-6, -22); g.lineTo(-6, -70); g.closePath(); inked(g, '#DFF3FF', 4); g.beginPath(); g.moveTo(6, -70); g.lineTo(6, -22); g.lineTo(92, -22); g.lineTo(54, -70); g.closePath(); inked(g, '#DFF3FF', 4); for (const sd of [-1, 1]) { ell(g, sd * 95, 40, 36, 36); inked(g, '#3D3F48', 5); ell(g, sd * 95, 40, 14, 14); g.fillStyle = '#C9CED4'; g.fill(); } GFX.sparkles(g, 0, -20, 200, t, 5, '#FFFFFF'); g.restore(); };
  ICON.jacket = (g, x, y, s, t) => { g.save(); g.translate(x, y); g.scale(s, s); g.beginPath(); g.moveTo(-60, -120); g.lineTo(-150, -80); g.lineTo(-170, 100); g.lineTo(-120, 100); g.lineTo(-110, -10); g.lineTo(-100, 120); g.lineTo(100, 120); g.lineTo(110, -10); g.lineTo(120, 100); g.lineTo(170, 100); g.lineTo(150, -80); g.lineTo(60, -120); g.quadraticCurveTo(0, -90, -60, -120); g.closePath(); inked(g, '#C98A55', 5); line(g, 0, -100, 0, 120, 5); for (let i = 0; i < 4; i++) { ell(g, 0, -60 + i * 44, 8, 8); g.fillStyle = INK; g.fill(); } g.restore(); };
  ICON.tomato = (g, x, y, s, t) => { MUM.prop(g, 'tomato', x, y + 10 * s, 0.9 * s, { t, sparkle: true }); };
  MUM.ICON = ICON;
  // ---- the game boss bar: a dark banner, the boss's name, a long red health bar, VS sparks
  F.bossBar = function (g, o) {
    if (!enter(g, o)) return; const t = o.time || 0, w = 1500, h = 300, hp = clamp(o.hp == null ? 1 : o.hp, 0, 1);
    rr(g, -w / 2 + 14, -h / 2 + 18, w, h, 30); g.fillStyle = 'rgba(0,0,0,0.35)'; g.fill(); rr(g, -w / 2, -h / 2, w, h, 30); inked(g, '#2A2433', LW() + 2);
    text(g, 'FINAL BOSS', -w / 2 + 60, -h / 2 + 70, { size: 52, weight: 900, color: '#FFB84A', align: 'left', letter: 4 }); text(g, o.label || 'VOICE NOTE', -w / 2 + 60, -h / 2 + 145, { size: 84, weight: 900, color: '#FFFFFF', align: 'left', letter: 3 });
    text(g, o.right || '9:00', w / 2 - 60, -h / 2 + 140, { size: 84, weight: 900, color: '#FFB84A', align: 'right' });
    rr(g, -w / 2 + 50, h / 2 - 90, w - 100, 56, 14); inked(g, '#4A1F24', 5); const fl = 0.85 + 0.15 * Math.sin(t * 8);
    rr(g, -w / 2 + 58, h / 2 - 82, (w - 116) * hp, 40, 10); g.fillStyle = `rgba(229,83,75,${fl})`; g.fill(); rr(g, -w / 2 + 58, h / 2 - 82, (w - 116) * hp, 14, 7); g.fillStyle = 'rgba(255,190,170,0.6)'; g.fill();
    for (let i = 1; i < 10; i++) line(g, -w / 2 + 58 + (w - 116) * i / 10, h / 2 - 82, -w / 2 + 58 + (w - 116) * i / 10, h / 2 - 42, 3, 'rgba(0,0,0,0.35)');
  };
  // ---- the breath meter: a tall lung gauge that stays full (o.level), the topic count ticking up (o.n), NO BREAKS
  F.breathMeter = function (g, o) {
    if (!enter(g, o)) return; const t = o.time || 0, lv = clamp(o.level == null ? 1 : o.level, 0, 1), n = o.n == null ? 6 : o.n;
    body(g, 760, 760, { band: C.teal, bandH: 130, title: 'BREATH', titleSize: 76 });
    rr(g, -280, -200, 180, 500, 60); inked(g, '#FFFFFF', 5); const fy = 290 - 480 * lv + Math.sin(t * 5) * 4; g.save(); rr(g, -280, -200, 180, 500, 60); g.clip(); g.fillStyle = '#7FC4C9'; g.fillRect(-280, fy, 180, 600); g.fillStyle = 'rgba(255,255,255,0.4)'; g.fillRect(-268, fy, 30, 600); g.restore(); rr(g, -280, -200, 180, 500, 60); inked(g, null, 5);
    text(g, '100%', -190, -250 + 10, { size: 52, weight: 900, color: C.teal });
    text(g, 'TOPICS', 140, -150, { size: 60, weight: 900, color: C.grey }); text(g, String(Math.floor(n)), 140, -10, { size: 190, weight: 900, color: INK });
    rr(g, 0, 140, 280, 110, 28); inked(g, '#FFE3E8', 5); text(g, '0 BREAKS', 140, 196, { size: 54, weight: 900, color: C.red, maxW: 260 });
  };
  // ---- the SUBSCRIBE sticker: a red pill with a bell (generic, no logo); o.press 0..1 squashes it, o.done greys it to SUBSCRIBED
  F.subscribeButton = function (g, o) {
    if (!enter(g, o)) return; const pr = clamp(o.press || 0, 0, 1), done = clamp(o.done || 0, 0, 1), w = 900, h = 220, sq = 1 - 0.08 * Math.sin(pr * Math.PI);
    g.scale(1 / sq, sq); rr(g, -w / 2 + 12, -h / 2 + 18, w, h, h / 2); g.fillStyle = 'rgba(70,32,16,0.25)'; g.fill(); rr(g, -w / 2, -h / 2 + 10 * pr, w, h, h / 2); inked(g, done > 0.5 ? '#9AA0A6' : '#E5534B', LW() + 3);
    g.save(); g.translate(-w / 2 + 130, 10 * pr); GFX.bell(g, 0, 0, 1.3, done > 0.5 ? 0 : Math.sin((o.time || 0) * 10) * 0.2); g.restore();
    text(g, done > 0.5 ? 'SUBSCRIBED' : 'SUBSCRIBE', 70, 8 + 10 * pr, { size: 104, weight: 900, color: '#FFFFFF', letter: 2, maxW: w - 260 });
  };
  // ---- a topic card: an icon on a cream card and its label
  F.topicCard = function (g, o) { if (!enter(g, o)) return; body(g, 560, 560, {}); ICON[o.icon || 'cake'](g, 0, -50, 1.1, o.time || 0); if (o.label) text(g, o.label, 0, 205, { size: 60, weight: 900, maxW: 500 }); };
  // ---- the notebook of hand-written phone steps, open; o.lines the steps, o.k in
  F.notebook = function (g, o) {
    if (!enter(g, o)) return; const lines = o.lines || ['1. press the mic', '2. hold, then talk', '3. let go = SENT'], w = 900, h = 560;
    for (const sd of [-1, 1]) { g.save(); g.scale(sd, 1); g.beginPath(); g.moveTo(0, -h / 2 + 10); g.quadraticCurveTo(w / 4, -h / 2 - 20, w / 2, -h / 2 + 4); g.lineTo(w / 2, h / 2); g.quadraticCurveTo(w / 4, h / 2 - 24, 0, h / 2 - 4); g.closePath(); inked(g, '#FFFDF5', LW()); for (let i = 0; i < 8; i++) line(g, 30, -h / 2 + 80 + i * 60, w / 2 - 30, -h / 2 + 80 + i * 60, 2, '#BFD9E6'); g.restore(); }
    line(g, 0, -h / 2 + 10, 0, h / 2 - 4, 4);
    lines.forEach((ln, i) => { const k = clamp(o.page == null ? 1 : o.page * lines.length - i, 0, 1); if (k <= 0) return; g.save(); g.globalAlpha *= k; text(g, ln, i < 2 ? -w / 4 : w / 4, -h / 2 + 120 + (i % 2) * 180 + (i >= 2 ? 0 : 0), { size: 50, weight: 700, font: "'Comic Sans MS', 'Chalkboard SE', " + FONT, color: '#2E4C8A', maxW: w / 2 - 50 }); g.restore(); });
  };

  // ================================================================ the running gag: MESSAGE n, the same entrance every time
  // A hard cut to the warm ground; the card pops in at the left 0.1 s in (S.cue('msg_card', at)), its number badge a beat later; Mum's
  // thread on the phone at the right gains message n at o.arrive (S.cue('msg_in', arrive)). n = 3 is the alarm: red card, beacons.
  MUM.MSG = { x: 600, y: 520, phoneX: 1400 };
  MUM.msgShot = function (c, n, o) {
    o = o || {}; const t = c.t, t0 = c.shot.at, al = n === 3;
    YC.ground(c, al ? 'rose' : (o.ground || 'peach'));
    if (al) { const fl = 0.5 + 0.5 * Math.sin(t * 9); c.g.save(); c.g.globalCompositeOperation = 'multiply'; const gr = c.g.createRadialGradient(960, 540, 300, 960, 540, 1200); gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(1, `rgba(220,60,50,${0.35 + 0.25 * fl})`); c.g.fillStyle = gr; c.g.fillRect(0, 0, W, H); c.g.restore(); }
    const arrive = o.arrive == null ? t0 + 0.9 : o.arrive, ak = seg(t, arrive, arrive + 0.45);
    const msgs = o.messages || (n === 5 ? MUM.thread(4) : MUM.thread(n, ak));
    MUM.phone(c, n === 5 && t > arrive ? 'typing' : 'thread', { x: MUM.MSG.phoneX, y: 540, scale: 1, bg: false, contact: 'Mum', messages: msgs, typing: n === 5 && t > arrive, typingK: ak, time: o.clock || '', t, imgText: 1 });
    const k = seg(t, t0 + 0.08, t0 + 0.5), bk = seg(t, t0 + 0.32, t0 + 0.62);
    MUM.card(c, 'messageCard', { x: MUM.MSG.x, y: MUM.MSG.y + FILM.slide(t, t0 + 0.08, 60, 0.5, 'outCubic'), scale: 0.92, n, alarm: al, glow: n === 5 ? 0.6 : 0, k, badgeK: bk, time: t });
    if (o.label) { const lk = seg(t, o.label[1], o.label[1] + 0.35); if (lk > 0) STAGE.tag(c, MUM.MSG.x, 820, o.label[0], { t0: o.label[1] }); }
  };

  // ================================================================ the end screen (Q10's wave runs straight into it)
  // the living room softened behind the right two-thirds, you small at the left: a wave until o.waveUntil, then the phone in hand with an
  // idle loop; a final rose pings in on it at o.ping. The right two-thirds stay quiet for YouTube's end-screen elements.
  MUM.endScreen = function (c, o) {
    const t = c.t, g = c.g; MUM.softLiving(c, 'evening', 0.5, 14);
    const waving = o.waveUntil != null && t < o.waveUntil, got = o.ping != null && t > o.ping + 0.3;
    const idle = { dy: -FILM.breath(t, 1) * 2.6, nod: 0.18 * FILM.wob(t, 0.3, 23), turn: 0.08 + 0.14 * FILM.wob(t, 0.15, 29), blinks: [0, 1, 2, 3, 4, 5, 6, 7].map(i => (o.ping || t) - 2.2 + i * 1.7) };
    const f = MUM.you(c, Object.assign({ x: 360, y: 1000, s: 0.78, face: 1, pose: waving ? 'wave' : 'stand', hold: waving ? null : 'phone_front', expr: waving || got ? 'happy' : 'sweet', look: waving ? [0, 0] : got ? [0.2, 0.6] : [0.3, 0.3], phoneGlow: got ? 1 : 0.3 }, idle));
    if (o.ping == null) return f;
    const st = FILM.pop(t, o.ping, 0.32), hand = f.A ? f.A.handR : [420, 640];
    const pul = 1 + 0.05 * Math.sin(t * 4.2); GFX.at(g, hand[0] + 240, hand[1] - 290, { sx: st.sx * pul, sy: st.sy * pul, a: st.a, on: st.on }, q => { rr(q, -120, -100, 240, 200, 30); inked(q, '#FFFFFF', 6); MUM.image(q, 'rose', -100, -80, 200, 160, { t, text: 0 }); q.beginPath(); q.moveTo(-60, 98); q.lineTo(-110, 150); q.lineTo(-10, 98); q.closePath(); inked(q, '#FFFFFF', 6); q.beginPath(); q.rect(-58, 90, 46, 14); q.fillStyle = '#FFFFFF'; q.fill(); });
    return f;
  };

  // ================================================================ small staging helpers
  // a pointing finger (your hand, teal cuff) coming in from the bottom to (x, y), k 0..1 in, press 0..1 pushes it
  MUM.finger = function (g, x, y, k, press, s) {
    if (k <= 0) return; s = s || 1; const off = (1 - ease.outCubic(k)) * 600 + 18 * (1 - press) - 18; g.save(); g.translate(x, y + off * s); g.scale(s, s); g.rotate(-0.18);
    rr(g, -70, 160, 140, 400, 40); inked(g, '#3A8594', LW() + 1); rr(g, -76, 150, 152, 46, 18); inked(g, '#2F7280', LW());
    rr(g, -62, 40, 124, 150, 50); inked(g, '#FCEBCB', LW() + 1); rr(g, -18, -60, 40, 140, 20); inked(g, '#FCEBCB', LW() + 1); ell(g, 2, -40, 12, 10); g.fillStyle = 'rgba(255,255,255,0.7)'; g.fill();
    for (let i = 0; i < 3; i++) { rr(g, -60 + i * 0, 60 + i * 34, 30, 30, 12); }
    g.restore();
  };
  // little speech bubble (a word, never over a face): world (x, y) its centre, the tail toward [tx, ty]
  MUM.word = function (g, x, y, s, words, tail, o) {
    o = o || {}; g.save(); g.translate(x, y); g.scale(s, s); g.font = `900 ${o.size || 64}px ${FONT}`; const w = g.measureText(words).width + 70, h = (o.size || 64) * 1.6;
    if (tail) { const tx = (tail[0] - x) / s, ty = (tail[1] - y) / s; g.beginPath(); g.moveTo(-w * 0.12, h * 0.3); g.lineTo(tx * 0.5, ty * 0.5); g.lineTo(w * 0.08, h * 0.3); g.closePath(); inked(g, o.fill || '#FFFFFF', LW()); }
    rr(g, -w / 2, -h / 2, w, h, h / 2); inked(g, o.fill || '#FFFFFF', LW()); text(g, words, 0, 4, { size: o.size || 64, weight: 900, color: o.color || INK }); g.restore();
  };
  // a soft veil over what is drawn (sincere beats in a softened set)
  MUM.soften = function (c, key, draw, blur, veil) {
    const cv = FILM.cache('mum|soft|' + key, q => { q.filter = `blur(${blur == null ? 10 : blur}px)`; draw(q); q.filter = 'none'; q.fillStyle = `rgba(255,246,230,${veil == null ? 0.35 : veil})`; q.fillRect(0, 0, W, H); });
    c.g.drawImage(cv, 0, 0);
  };
  // the living room softened (the kit's set drawn into a cache, blurred, a cream veil)
  MUM.softLiving = function (c, tod, veil, blur) { MUM.soften(c, 'living|' + tod + '|' + veil + '|' + blur, q => { const S = SK('living'); if (S) { S(q, { tod }); const F2 = SK('livingFront'); if (F2) F2(q, { tod }); } else { q.fillStyle = '#C19280'; q.fillRect(0, 0, W, H); } }, blur == null ? 10 : blur, veil); };
  MUM.softKitchen = function (c, veil, blur, night) { MUM.soften(c, 'kitchen|' + veil + '|' + blur + '|' + (night || 0), q => { const S = SK('mumKitchen'); if (S) { S(q, {}); const F2 = SK('mumKitchenFront'); if (F2) F2(q, {}); if (night) { q.globalCompositeOperation = 'multiply'; q.fillStyle = `rgba(70,78,140,${0.55 * night})`; q.fillRect(0, 0, W, H); q.globalCompositeOperation = 'source-over'; } } else { q.fillStyle = '#F6DDB8'; q.fillRect(0, 0, W, H); } }, blur == null ? 10 : blur, veil); };
})(window);
