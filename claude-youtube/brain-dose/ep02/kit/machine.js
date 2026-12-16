/*!
 * machine.js: Brain Dose Ep 02, "Machine and phone". The Relief Machine, its tickets and gear, the phone and its
 * screens, the paper waveform, the tape, the six notes. Additive: everything is added through POPW.ep02.add and
 * called as POPW.ep02.<name>(...). Load after pop_world.js and ep02_kit.js; no other kit file is needed.
 * Sheets (what each piece looks like, at the sizes it is used): kit/sheets/machine/01_turnaround .. 05_paper (.html, .png).
 *
 * Shared rules
 *   Props are (g, x, y, s, opts) -> anchors, in the page's px. Points are {x, y}; circles add r.
 *   Rects of pieces that can be turned (ticket, phone, held tickets, wavePaper.flat) are given by their CENTRE:
 *   {x, y, w, h, rot}. Rects of ticketBars are plain {x, y, w, h} (top left).
 *   Motion comes only from opts.t (seconds, stepped on floor(t * 12)) and from state options (u 0-1 and the like).
 *   Colours are tokens of POPW.ep02.TOK (pass a token NAME to any colour option). Ochre = the machine, its gear, its
 *   tickets, its seal. rec = record lights and dots only.
 *   Words are drawn only where they can be read: under 22 px on the page they become ruled bars, by themselves.
 *
 * machine(g, x, y, s, opts) -> anchors                              origin = the centre of its base, on a surface
 *   Size: 1 unit = s px. The body is 93 units tall, 78 wide at the plinth; about 113 tall with the arm at rest.
 *         Large in its own space: s 5 to 6. On the bedside table: s 1.15 to 1.25. The arm reaches 85 units from the shoulder.
 *   turn      0 = three-quarter towards Nora (default) · 1 = facing us · 1.5 = its far side · 2 = its back (the hatch).
 *             Any value from -0.55 (side on, gear window) to 2. Or yaw (degrees) directly.
 *   facing    1 (default): its front points to screen right · -1: to screen left. Nothing is mirrored (type stays readable).
 *   arm       'rest' | 'take' | 'offer' | 'offerUs' | 'tuck' | 'rise' | 'wait'   with u 0-1 and from (the pose it leaves, default 'rest')
 *               rest     folded above the roof, grip empty
 *               take     the grip goes down to the printed ticket on the tray (open on the way, closed at u 1)
 *               offer    holds the ticket out by its end to a page point: to {x, y} (default: out in front, towards facing)
 *               wait     the same as offer, with a small nod of the wrist every 2.5 s when t is given (the final take)
 *               offerUs  holds the ticket up to the camera, face on (use with turn about 1)
 *               tuck     puts the ticket down at a page point: to {x, y}, e.g. below the counter's edge (draw the counter's
 *                        front after the machine if the hand should go behind it)
 *               rise     lifts the ticket up, poised and ready (row 35)
 *             hold true|false: a ticket in the grip (default: true for offer, wait, offerUs, tuck, rise). grip 0-1 opens the fingers.
 *             ticket {...}: options of `ticket` for the held and the printed ticket (seal, edge, text, ...).
 *             With from: 'take' the ticket turns up off the tray as u goes 0 to 0.5 and the tray is left empty.
 *   print     0-1: a ticket slides out of the slot onto the tray (set it back to 0 once the arm holds it, unless from is 'take')
 *   feed      0-1: paper goes in at the slot in the crown (0 = all of it above, 1 = gone). feedLen (units, 70), feedWave(q) -> -1..1
 *   gear      true: a half-tooth step per drawing of t (the motor runs) · or a step count. Seen through the round window.
 *   casing    0-1: the side door with the window swings open on the works (gear, pinion, mainspring, a needle on ticks)
 *   tension   0-1: the mainspring winds tight, the needle climbs, the machine stands a little taller (posture -1..1 overrides)
 *   hatch     0-1: the brass inspection hatch on its back opens on one square button. button {colour: 'cream', side, press 0-1}
 *   stamp     0-1: the seal die under the brow comes down onto the tray (pair it with ticket: {seal})
 *   shuffle   phase (0, 1, 2 ...: one small step per whole number; it rocks from foot to foot), dir 1 | -1.
 *             machine.walk(u, n, stride) -> {dx, shuffle}: add dx to x and pass shuffle on.
 *   squeak    0-1: three short ticks off a joint. squeakAt 'elbow' | 'shoulder' | 'wrist' | 'hatch' | 'feet' (default: elbow; feet while it shuffles)
 *   also      lean (shear), squash, lw, ink, line (the cream edge colour), enamel, enamelShade, dark
 *   -> { base, slot, tray, feed (the crown slot), feedTop {x, y} (the paper's upper end, while feed < 1: the feed paper
 *        is 23 x s px wide, centred on feed; bring wavePaper's end there), top,
 *        tip (the grip), wrist, elbow, shoulder, reach, holding, held (= holding),
 *        ticket {x, y, w, h, rot} (the held one; or the printed one on the tray, with flat: true), ticketPrint (the word on the held
 *        ticket: for a thumb), ticketFree (its free end: where a hand would take it). With hold: false on an arm that
 *        holds by default (offer, wait, offerUs, tuck, rise) the ticket is not drawn but ticket, ticketPrint and
 *        ticketFree still say where it would be (held: false): one call per frame is enough for the hand-over.
 *        hatch {x, y, w, h}, button {x, y, w, h} (while the hatch is open and seen), die, gearWindow {x, y, r, rx} (null when unseen),
 *        yaw, facing, box }
 *
 * ticket(g, x, y, s, opts) -> anchors                               origin = its centre · 400 x 200 px at s 1
 *   s 1 is the smallest size at which its words are 22 px (ONE ADMISSION, NO. 002, the edge line; RELIEF is 60).
 *   text 'RELIEF' | null · admit true (ONE ADMISSION above, NO. 002 up the stub) · ticks true (the ruled bars)
 *   edge 'NEGATIVE REINFORCEMENT' | null: a band along the lower edge; edgeU 0-1 types it on
 *   seal 0-1: the seal of approval lands (a scalloped ring and a tick, across the perforation)
 *   price 0-1: a tail prints below the ticket, "One chance to find out."
 *   flip 0-1: turns over to its back, a photograph: photo(g, rect) draws it (rect {x, y, w, h}, top left, in the ticket's
 *             own units, already clipped); a plain group-photo stand-in otherwise
 *   rot · mask(g, anchors): called last, in page px, for a thumb over the print (Cast's hand) · colour, print, ink, lw
 *   -> { centre, rect, corners[4], ends {L, R}, print (the word), admit, stub, seal {x, y, r}, edge, price, bottom, top,
 *        back (true when the back shows), photo, s, rot }
 *
 * ticketBars(g, {xs, top, floorY | floorAt(x, i), w 64, u | us[] (0-1: each bar grows from the floor), text 'RELIEF' | null,
 *                feet true, wobble, colour, print, ink, lw}) -> { bars: [{x, top, floor, rect, foot} | null], gaps: [{x, w, cx}], w }
 *   Tall tickets stood on end as bars, each on two little brass feet on that floor (page px; no origin).
 *
 * gear(g, x, y, r, {teeth 12, a (rad), step (half teeth), depth, holes 5, colour, shade, ink, lw}) -> { centre, r, root, teeth, pitch, tooth, tip(i) }
 *
 * phone(g, x, y, s, opts) -> anchors                                origin = its centre · 50 x 100 px at s 1 · rot
 *   An invented handset: ink body, paper screen. Close-up s 10 (words read with the frame at 480 px wide); words are
 *   22 px or more from about s 6; a word that would be under 22 px is a ruled bar (DELETE / SEND from about s 5.1
 *   down); below s 1.6 only the dot, the trace and blocks remain.
 *   screen 'recorder' (default) | 'message' | 'draft' | 'off'
 *   recorder  state 'recording' (the dot is lit; with t it blinks and the trace runs) | 'stopped' | 'deleted' (the trace gone)
 *             | 'playing' (row 5: an ink play mark in the dot's place, head 0-1 = the playhead, a slate line across the
 *             trace; the bars before it ink, after it soft) · play true (with 'stopped': the play mark instead of the ring)
 *             u 0-1 (how much of the take is on the trace) · trace(q, i) -> 0-1 (your own levels) · pulse 0-1 (row 27: her pulse)
 *             press 'del' | 'send' · dot true|false (force the light)        -> dot, trace, bin, del, send
 *                                                                               (+ play when stopped or playing, head when playing)
 *   message   header `ELLIE • little sister` with dot 0-1 (the red dot beside her name; dotBlink with t)
 *             text (the bubble `Still awake? Can you send the boat song?`; false hides it)
 *             voice (the voice message: false hides it) with playing true|false and u 0-1 (progress);
 *             voiceTrace(q, i) -> 0-1: the bubble's 16 bars from your own levels (row 31: the two taps), as the recorder's trace
 *             transcript 0-1 (`How does it end again?`, a word at a time) · reply 'none' | 'empty' (a dashed place) | 'sent'
 *             compose 'idle' | 'recording' | 'stopped' · press 'send'        -> dot, text, bubble, play, transcript, reply, recDot, send
 *   draft     ruled lines, no words: lines 4, typed 0-1, cursor true|false (default: it blinks with t), close 0-1 (the lines
 *             go, then the field shuts) · press 'send'                        -> cursor, field, send
 *   also      body, rim, paper, ink, lw
 *   -> the screen's anchors above, and { centre, body, screen, top, bottom, left, right, corners[4], s, rot }
 *      (hands are Cast's: draw the back layer, the phone, then the thumb on `send` / `del` / `bin`)
 *
 * phoneStand(g, x, y, s, {layer 'all' | 'back' | 'front', lean, phone (the phone's s, default s), colour, shade, ink})
 *   origin = its foot's centre on a surface. -> { base, seat, phone (the centre for that phone), phoneAt(s), rot, top }
 *   Draw layer 'back', the phone at .phone, then layer 'front'.
 *
 * recLight(g, x, y, r, {on true | 0-1 (it pops on), blink (with t), ring 0-1 (one flat ring opening), socket, off}) -> { x, y, r, on }
 *
 * wavePaper(g, x, y, s, opts) -> anchors                            origin = the left end of the strip, on its centre line
 *   A paper strip 150 units high with one ink line; world X runs along it (0 to 1900): the bus's peak at 560, the fan's
 *   peak at 980, the flat stretch from 1250 to 1560 (wavePaper.AT; `at` overrides).
 *   w (the length shown, default 1900) · scroll (the world X at the left end: track by raising it) · drawn 0-1 (how far the line is inked)
 *   bus 0-1 (a tiny bus rides over the first peak) · fan 0-1 (the second peak gives way to a small fan; with t it turns and wobbles)
 *   rot (e.g. Math.PI / 2 to hang it) · colour, trace, traceW, ink, lw
 *   -> { left, right, rect, flat {x, y, w, h, rot, a, b} (where the laugh should be; a and b are its ends on the line),
 *        peak, bus {x, y, rot}, fan {x, y, r}, pen (the inked end), at(X) -> the line's point at world X, h }
 *   Into the machine: machine {feed} draws the same line going in at its crown; bring the strip's end to machine.feed.
 *
 * tape(g, {path: [{x, y}, ...] (page px, smoothed), u 0-1 (how much of the path has tape on it), w 18, r 78 (the reel),
 *          side 1 | -1 (which side of the path the reel sits), spool {x, y} | false, empties, colour 'soft', reel, ink, lw})
 *   -> { head {x, y, ang}, spool {x, y, r, wound}, start, length, at(q) -> {x, y, ang} }   (follow it backwards with at(q))
 *
 * sixNotes(g, x, y, s, opts) -> anchors                             origin = the left end of its plain line
 *   Six marks at the tune's heights (EP.SONG.step, EP.SONG.at) and a dashed, empty seventh place. w 560 (four beats), stepH 30.
 *   u: the travelling dot; 0 = on "Lit", 5 = on "me", 6 = in the empty place (-1 or no u: no dot). Marks fill as it passes.
 *      sixNotes.uAt(sec) gives u for a time in seconds after "Lit".
 *   stamp 0-1 (the machine's seal die comes down on "me") · seal 0-1 (the seal it leaves) · cut 0-1 (the line that ends the figure; default = seal)
 *   show 0-1 (the marks arrive one by one) · ink 'line', hollow 'forest' (the ground's colour), dotColour 'line' ('rec' only when the caller names
 *      it), sealColour 'ochre', lw
 *   -> { marks[6], slot {x, y, w, h}, me, dot, die, line {a, b}, top, w, h }
 */
(function (root) {
  'use strict';
  const POPW = root.POPW;
  if (!POPW || !POPW.ep02) throw new Error('ep02/kit/machine.js: load pop_world.js and ep02_kit.js first');
  const K = POPW.ep02, TOK = K.TOK;
  const TAU = Math.PI * 2, DEG = Math.PI / 180;
  const SANS = '"Lato", "Inter", Arial, sans-serif', SERIF = '"Marcellus", Georgia, "Times New Roman", serif';

  // ------------------------------------------------------------------ helpers
  const D2 = t => Math.floor((t || 0) * 12 + 1e-6);
  const cl = (v, a, b) => Math.max(a, Math.min(b, v));
  const cl01 = v => Math.max(0, Math.min(1, +v || 0));
  const lerp = (a, b, u) => a + (b - a) * u;
  const smooth = u => { u = cl01(u); return u * u * (3 - 2 * u); };
  const hash = (a, b) => { const h = Math.imul((a | 0) ^ 0x45d9f3b, 0x27d4eb2d) ^ Math.imul((b | 0) + 0x165667b1, 0x85ebca6b); return (h ^ (h >>> 15)) | 0; };
  const jit = (i, s) => ((hash(i, s) >>> 0) % 1000) / 1000 - 0.5;
  const pt = p => (Array.isArray(p) ? { x: p[0], y: p[1] } : p);
  const TOKV = new Set(Object.keys(TOK).map(k => TOK[k]).filter(v => typeof v === 'string').map(v => v.toUpperCase()));
  function col(c, d) {   // a token's name (or one of the tokens' own values); anything else is refused
    if (c == null || c === true) c = d;
    const v = typeof TOK[c] === 'string' ? TOK[c] : (typeof c === 'string' && TOKV.has(c.toUpperCase()) ? c : null);
    if (!v) throw new Error('ep02 machine.js: colour "' + c + '" is not a token of POPW.ep02.TOK');
    K.guard(v, 'machine.js colour');
    return v;
  }
  const ls = (g, px) => { if ('letterSpacing' in g) g.letterSpacing = (+px || 0).toFixed(2) + 'px'; };
  const seg = (g, x0, y0, x1, y1) => { g.beginPath(); g.moveTo(x0, y0); g.lineTo(x1, y1); g.stroke(); };
  const rr = (g, x, y, w, h, r) => { g.beginPath(); g.roundRect(x, y, w, h, r); };
  // device px per unit of the current transform (for level of detail and minimum sizes)
  const devScale = g => { const m = g.getTransform(); return Math.sqrt(Math.abs(m.a * m.d - m.b * m.c)) || 1; };
  function mapA(a, f) {
    if (a == null) return a;
    if (Array.isArray(a)) return a.map(v => mapA(v, f));
    if (typeof a === 'object') { if (typeof a.x === 'number' && typeof a.y === 'number') return f(a); const o = {}; for (const k in a) o[k] = mapA(a[k], f); return o; }
    return a;
  }
  // a plain prop: origin (x, y), scale s, opts.rot; fn draws in local units and returns local anchors
  function prop(g, x, y, s, o, fn) {
    o = o || {}; s = s || 1;
    g.save(); g.translate(x, y); if (o.rot) g.rotate(o.rot); g.scale(s, s);
    g.lineCap = 'round'; g.lineJoin = 'round'; const lw = (o.lw != null ? o.lw : K.LW) / s; g.lineWidth = lw; g.strokeStyle = col(o.ink, 'ink');
    const a = fn(g, o, lw) || {};
    g.restore();
    const m = new DOMMatrix().translate(x, y).rotate((o.rot || 0) / DEG).scale(s, s);
    return mapA(a, p => { const q = m.transformPoint(new DOMPoint(p.x, p.y)); const r = Object.assign({}, p, { x: q.x, y: q.y }); for (const k of ['w', 'h', 'r']) if (p[k] != null) r[k] = p[k] * s; if (p.rot != null) r.rot = p.rot + (o.rot || 0); return r; });
  }
  // build a path in a plane's own coordinates (O origin, U and V its axes on screen); fill and stroke after, so lines keep their weight
  function onPlane(g, F, build) { g.save(); g.transform(F.u[0], F.u[1], F.v[0], F.v[1], F.o[0], F.o[1]); g.beginPath(); build(g); g.restore(); }
  const fillStroke = (g, fill, stroke) => { if (fill) { g.fillStyle = fill; g.fill(); } if (stroke) { g.strokeStyle = stroke; g.stroke(); } };

  // ================================================================== THE GEAR
  // teeth n, outer radius r, root radius r * (1 - depth); a = rotation (rad). Builds one path: rim, cut-outs and bore (fill it 'evenodd').
  function gearPath(g, cx, cy, r, n, a, o) {
    o = o || {};
    const r0 = r * (1 - (o.depth == null ? 0.2 : o.depth)), st = TAU / n, P = (rad, ang) => [cx + Math.cos(ang) * rad, cy + Math.sin(ang) * rad];
    for (let i = 0; i < n; i++) {
      const b = a + i * st, p0 = P(r0, b - st * 0.27), p1 = P(r, b - st * 0.15), p2 = P(r, b + st * 0.15), p3 = P(r0, b + st * 0.27);
      if (!i) g.moveTo(p0[0], p0[1]); else g.lineTo(p0[0], p0[1]);
      g.lineTo(p1[0], p1[1]); g.lineTo(p2[0], p2[1]); g.lineTo(p3[0], p3[1]);
      g.arc(cx, cy, r0, b + st * 0.27, b + st * 0.73);
    }
    g.closePath();
    const holes = o.holes == null ? 5 : o.holes, hr = o.holeR == null ? 0.17 : o.holeR;
    for (let i = 0; i < holes; i++) { const p = P(r * 0.5, a + (i + 0.5) * TAU / holes); g.moveTo(p[0] + r * hr, p[1]); g.arc(p[0], p[1], r * hr, 0, TAU); }
    if (o.bore !== false) { const br = r * (o.boreR == null ? 0.1 : o.boreR); g.moveTo(cx + br, cy); g.arc(cx, cy, br, 0, TAU); }
  }
  function gear(g, x, y, r, o) {
    o = o || {}; r = Math.max(2, +r || 60);
    const n = o.teeth || 12, st = TAU / n, a = (o.a || 0) + (o.step || 0) * st / 2 - Math.PI / 2;
    const lw = Math.min(o.lw != null ? o.lw : K.LW, Math.max(0.9, r * 0.05));
    g.save(); g.lineJoin = 'round'; g.lineCap = 'round'; g.lineWidth = lw;
    g.beginPath(); gearPath(g, x, y, r, n, a, { depth: o.depth, holes: o.holes, holeR: o.holeR });
    g.fillStyle = col(o.colour, 'ochre'); g.fill('evenodd'); g.strokeStyle = col(o.ink, 'ink'); g.stroke();
    if (r >= 26) {   // the hub: a deeper brass ring round the bore, and a shade ring inside the teeth
      g.beginPath(); g.arc(x, y, r * 0.24, 0, TAU); g.arc(x, y, r * 0.1, 0, TAU, true); g.fillStyle = col(o.shade, 'ochreDeep'); g.fill('evenodd'); g.stroke();
      g.beginPath(); g.arc(x, y, r * 0.1, 0, TAU); g.stroke();
      g.save(); g.lineWidth = lw * 0.7; g.strokeStyle = col(o.shade, 'ochreDeep'); g.beginPath(); g.arc(x, y, r * 0.74, 0, TAU); g.stroke(); g.restore();
    }
    g.restore();
    const tip = i => ({ x: x + Math.cos(a + i * st) * r, y: y + Math.sin(a + i * st) * r });
    return { centre: { x, y }, r, root: r * (1 - (o.depth == null ? 0.2 : o.depth)), teeth: n, pitch: st, tooth: tip(0), tip };
  }

  // ================================================================== THE TICKET
  // Local units: 400 x 200, centre origin; the stub is the right 78. Marcellus capitals, forest print on the ticket ochre.
  const TK = { w: 400, h: 200, stub: 78, r: 13, notch: 13, perf: 5.5, band: 34, tail: 58 };
  const TKX = TK.w / 2 - TK.stub, TKC = (-TK.w / 2 + TKX) / 2, TCX = TKC - 12, SEALR = 36;   // the perforation x; the main part's centre x; the print's centre x (room is left for the seal)
  function ticketPath(g) {
    const w = TK.w / 2, h = TK.h / 2, r = TK.r;
    g.moveTo(-w + r, -h); g.lineTo(TKX - TK.perf, -h); g.arc(TKX, -h, TK.perf, Math.PI, 0, true);
    g.lineTo(w - r, -h); g.arcTo(w, -h, w, -h + r, r); g.lineTo(w, -TK.notch); g.arc(w, 0, TK.notch, -Math.PI / 2, Math.PI / 2, true);
    g.lineTo(w, h - r); g.arcTo(w, h, w - r, h, r); g.lineTo(TKX + TK.perf, h); g.arc(TKX, h, TK.perf, 0, Math.PI, true);
    g.lineTo(-w + r, h); g.arcTo(-w, h, -w, h - r, r); g.lineTo(-w, TK.notch); g.arc(-w, 0, TK.notch, Math.PI / 2, -Math.PI / 2, true);
    g.lineTo(-w, -h + r); g.arcTo(-w, -h, -w + r, -h, r); g.closePath();
  }
  function sealMark(g, x, y, r, c, lw) {   // a seal of approval: a scalloped ring and a tick, in stamp ink (wordless)
    g.save(); g.translate(x, y); g.rotate(-0.2); g.strokeStyle = c; g.fillStyle = c; g.lineCap = 'round'; g.lineJoin = 'round';
    g.lineWidth = lw * 1.5; g.beginPath();
    for (let i = 0; i <= 96; i++) { const a = i / 96 * TAU, rad = r * (0.93 + 0.07 * Math.cos(a * 16)); const px = Math.cos(a) * rad, py = Math.sin(a) * rad; if (!i) g.moveTo(px, py); else g.lineTo(px, py); }
    g.closePath(); g.stroke();
    g.lineWidth = lw; g.beginPath(); g.arc(0, 0, r * 0.72, 0, TAU); g.stroke();
    g.lineWidth = lw * 2.6; g.beginPath(); g.moveTo(-r * 0.34, r * 0.02); g.lineTo(-r * 0.08, r * 0.3); g.lineTo(r * 0.38, -r * 0.3); g.stroke();
    g.restore();
  }
  // the face, in local units; px = device px per local unit (words under ~9 px become ruled bars)
  function ticketFace(g, o, lw, px) {
    const w = TK.w / 2, h = TK.h / 2, paperC = col(o.colour, 'ticket'), print = col(o.print, 'forest'), ink = col(o.ink, 'ink');
    const price = cl01(o.price), edge = o.edge ? String(o.edge) : null, greek = px * 22 < 9, tiny = px * 62 < 9;
    const text = o.text === undefined ? 'RELIEF' : o.text;
    // the price: a tail the machine prints below the ticket
    if (price > 0) {
      const tw = (TKX + w) - 20, tx = -w + 10, th = TK.tail * price;
      g.beginPath(); g.roundRect(tx, h - 6, tw, th + 6, [0, 0, 6, 6]); g.fillStyle = paperC; g.fill(); g.strokeStyle = ink; g.stroke();
      g.save(); g.beginPath(); g.rect(tx, h, tw, th); g.clip();
      g.fillStyle = print; g.textAlign = 'center'; g.textBaseline = 'alphabetic';
      if (!greek) { let fs = 26; g.font = `400 ${fs}px ${SERIF}`; ls(g, 0.3); const wd = g.measureText('One chance to find out.').width; if (wd > tw - 26) { fs *= (tw - 26) / wd; g.font = `400 ${fs}px ${SERIF}`; } g.fillText('One chance to find out.', tx + tw / 2, h + th - 18); ls(g, 0); }
      else g.fillRect(tx + 24, h + th - 30, tw - 48, 9);
      g.restore();
    }
    g.beginPath(); ticketPath(g); g.fillStyle = paperC; g.fill();
    g.save(); g.beginPath(); ticketPath(g); g.clip();
    if (edge) { g.fillStyle = col(o.bandColour, 'ochre'); g.fillRect(-w, h - TK.band, TK.w, TK.band); }
    // the perforation
    g.strokeStyle = print; g.lineWidth = Math.max(lw * 0.8, 1.6); g.setLineDash([7, 7]); seg(g, TKX, -h + 10, TKX, edge ? h - TK.band - 5 : h - 10); g.setLineDash([]);
    if (price > 0) { g.setLineDash([5, 6]); seg(g, -w + 30, h - 1.5, TKX - 26, h - 1.5); g.setLineDash([]); }
    g.fillStyle = print; g.textAlign = 'center'; g.textBaseline = 'alphabetic';
    const dy = edge ? -15 : 0;
    if (tiny) {   // far away: ink bars where the words are
      if (text) g.fillRect(TCX - 92, -20 + dy, 184, 34);
      if (o.admit !== false) g.fillRect(TCX - 70, -62 + dy, 140, 9);
      g.fillRect(TKX + 32, -52 + dy, 12, 104);
    } else {
      if (o.admit !== false) {
        if (greek) g.fillRect(TCX - 84, -64 + dy, 168, 10);
        else { g.font = `400 22px ${SERIF}`; ls(g, 3.2); g.fillText('ONE ADMISSION', TCX + 1.6, -46 + dy); }
      }
      if (text) { g.font = `400 60px ${SERIF}`; ls(g, 5); g.fillText(String(text), TCX + 2.5, 22 + dy); }
      // NO. 002 up the stub
      if (o.admit !== false) {
        g.save(); g.translate(TKX + 47, dy); g.rotate(-Math.PI / 2);
        if (greek) g.fillRect(-52, -8, 104, 10); else { g.font = `400 22px ${SERIF}`; ls(g, 2.6); g.fillText('NO. 002', 1.3, 0); }
        g.restore();
      }
      ls(g, 0);
    }
    // the ruled ticks under the word (not a code that scans: plain bars)
    if (o.ticks !== false && !tiny) {
      const y0 = 48 + dy, n = 26; let x = TCX - 84;
      for (let i = 0; i < n && x < TCX + 84; i++) { const bw = 2 + ((hash(i, 5) >>> 0) % 3) * 1.4; g.fillRect(x, y0, bw, edge ? 15 : 22); x += bw + 2.6 + ((hash(i, 9) >>> 0) % 2) * 1.6; }
    }
    if (edge) {
      const n = Math.round(cl01(o.edgeU == null ? 1 : o.edgeU) * edge.length), str = edge.slice(0, n);
      if (greek) g.fillRect(-w + 26, h - 22, (TK.w - 52) * n / edge.length, 9);
      else {   // across the whole lower edge, typed on from the left; it keeps its place while it grows
        let fs = 22, sp = 1.1; g.font = `400 ${fs}px ${SERIF}`; ls(g, sp); let full = g.measureText(edge).width;
        if (full > TK.w - 40) { sp = 0.2; ls(g, sp); full = g.measureText(edge).width; }
        if (full > TK.w - 40) { fs *= (TK.w - 40) / full; g.font = `400 ${fs}px ${SERIF}`; full = TK.w - 40; }
        g.textAlign = 'left'; g.fillStyle = print; g.fillText(str, -full / 2, h - 9.5); ls(g, 0);
      }
    }
    const seal = cl01(o.seal);
    if (seal > 0) { const k = 1 + 0.16 * (1 - seal); g.save(); g.translate(TKX - 14, edge ? 30 : 46); g.scale(k, k); sealMark(g, 0, 0, SEALR, print, Math.max(lw, 2.2)); g.restore(); }
    g.restore();
    g.beginPath(); ticketPath(g); g.strokeStyle = ink; g.lineWidth = lw; g.stroke();
    return { dy };
  }
  // the back: a photograph (the page's callback draws it; a plain stand-in otherwise)
  function photoStandIn(g, r) {
    g.fillStyle = TOK.slatePale; g.fillRect(r.x, r.y, r.w, r.h);
    g.fillStyle = TOK.slate; g.fillRect(r.x, r.y + r.h * 0.78, r.w, r.h * 0.22);
    const rows = [[5, 0.44, 1], [6, 0.66, 0]], hr = r.h * 0.095;
    rows.forEach(([n, fy, gapRow], j) => {
      for (let i = 0; i < n; i++) {
        if (j === 1 && i === 3) continue;   // the gap in the second row
        const cx = r.x + r.w * (0.5 + (i - (n - 1) / 2) * 0.135), cy = r.y + r.h * fy;
        g.fillStyle = [TOK.cream, TOK.slate, TOK.plumPale, TOK.mossPale][(i + j * 2) % 4];
        g.beginPath(); g.roundRect(cx - hr * 1.35, cy + hr * 0.8, hr * 2.7, r.h, hr); g.fill();
        g.fillStyle = TOK.cream; g.beginPath(); g.arc(cx, cy, hr, 0, TAU); g.fill();
        g.fillStyle = TOK.ink; g.beginPath(); g.arc(cx, cy - hr * 0.2, hr * 1.02, Math.PI * 1.05, Math.PI * 1.95); g.closePath(); g.fill();
      }
    });
  }
  function ticketBack(g, o, lw) {
    const w = TK.w / 2, h = TK.h / 2, ink = col(o.ink, 'ink');
    g.beginPath(); ticketPath(g); g.fillStyle = col(o.colour, 'ticket'); g.fill();
    const r = { x: -TKX + 14, y: -h + 14, w: (TKX + w) - 28, h: TK.h - 28 };   // mirrored: the stub is on the left of the back
    g.save(); g.beginPath(); g.rect(r.x, r.y, r.w, r.h); g.clip();
    g.fillStyle = TOK.paper; g.fillRect(r.x, r.y, r.w, r.h);
    if (typeof o.photo === 'function') o.photo(g, r); else photoStandIn(g, r);
    g.restore();
    g.strokeStyle = ink; g.lineWidth = lw * 0.8; g.strokeRect(r.x, r.y, r.w, r.h);
    g.save(); g.strokeStyle = col(o.print, 'forest'); g.lineWidth = Math.max(lw * 0.8, 1.6); g.setLineDash([7, 7]); seg(g, -TKX, -h + 10, -TKX, h - 10); g.setLineDash([]);
    g.fillStyle = col(o.print, 'forest'); for (let i = 0; i < 4; i++) g.fillRect(-w + 26 + i * 12, -44, 5, 88);
    g.restore();
    g.beginPath(); ticketPath(g); g.strokeStyle = ink; g.lineWidth = lw; g.stroke();
    return r;
  }
  function ticket(g, x, y, s, o) {
    o = o || {}; s = s || 1;
    const flip = cl01(o.flip), cf = Math.cos(flip * Math.PI), back = flip > 0.5, kx = Math.max(0.03, Math.abs(cf));
    const lwOut = o.lw != null ? o.lw : K.LW;
    g.save(); g.translate(x, y); if (o.rot) g.rotate(o.rot); g.scale(s * kx, s * (1 + 0.04 * Math.sin(flip * Math.PI)));
    g.lineCap = 'round'; g.lineJoin = 'round';
    const lw = lwOut / s, px = devScale(g) / Math.sqrt(kx) ;
    let face = null, photo = null;
    if (back) photo = ticketBack(g, o, lw); else face = ticketFace(g, o, lw, px);
    g.restore();
    const m = new DOMMatrix().translate(x, y).rotate((o.rot || 0) / DEG).scale(s * kx, s);
    const P = (lx, ly) => { const q = m.transformPoint(new DOMPoint(lx, ly)); return { x: q.x, y: q.y }; };
    const w = TK.w / 2, h = TK.h / 2, dy = face ? face.dy : 0, rot = o.rot || 0;
    const R = (cx, cy, rw, rh) => Object.assign(P(cx, cy), { w: rw * s * kx, h: rh * s, rot });   // a rect given by its CENTRE (it may be turned)
    const a = {
      centre: P(0, 0), rect: R(0, 0, TK.w, TK.h), corners: [P(-w, -h), P(w, -h), P(w, h), P(-w, h)], ends: { L: P(-w, 0), R: P(w, 0) },
      print: R(TCX, 2 + dy, 250, 64), admit: R(TCX, -54 + dy, 220, 26), stub: R(TKX + 39, 0, 78, TK.h),
      seal: Object.assign(P(TKX - 14, o.edge ? 30 : 46), { r: SEALR * s }), edge: R(0, h - TK.band / 2, TK.w, TK.band),
      price: R(TKC, h + TK.tail / 2, TKX + w - 20, TK.tail), bottom: P(TKC, h + TK.tail * cl01(o.price)), top: P(0, -h),
      back, photo: photo ? R(photo.x + photo.w / 2, photo.y + photo.h / 2, photo.w, photo.h) : null, s, rot,
    };
    if (typeof o.mask === 'function') { g.save(); o.mask(g, a); g.restore(); }   // e.g. Nora's thumb over the print (Cast's), in page px
    return a;
  }
  // tall vertical tickets standing as bars across a room
  function ticketBars(g, o) {
    o = o || {};
    const xs = o.xs || [], top = o.top == null ? -40 : o.top, w = o.w || 64, lw = o.lw != null ? o.lw : K.LW, u = o.u == null ? 1 : cl01(o.u);
    const fa = typeof o.floorAt === 'function' ? o.floorAt : () => (o.floorY == null ? 1000 : o.floorY);
    const paperC = col(o.colour, 'ticket'), print = col(o.print, 'forest'), ink = col(o.ink, 'ink'), feet = o.feet !== false, out = [];
    g.save(); g.lineCap = 'round'; g.lineJoin = 'round';
    xs.forEach((bx, i) => {
      const fy = fa(bx, i), footH = feet ? w * 0.2 : 0, y1 = fy - footH, len = (y1 - top), ui = Array.isArray(o.us) ? cl01(o.us[i]) : u;
      if (ui <= 0) { out.push(null); return; }
      const y0 = y1 - len * ui, wob = (o.wobble || 0) * jit(i, 3) * 2;
      g.save(); g.translate(bx, 0); if (wob) { g.translate(0, y1); g.rotate(wob); g.translate(0, -y1); }
      // the feet: the machine's own little brass feet, set on this floor
      if (feet) {
        for (const sx of [-1, 1]) {
          const cx = sx * w * 0.24;
          g.fillStyle = TOK.ochreDeep; g.strokeStyle = ink; g.lineWidth = lw;
          g.beginPath(); g.rect(cx - w * 0.07, y1 - 2, w * 0.14, footH * 0.6 + 2); g.fill(); g.stroke();
          g.beginPath(); g.ellipse(cx, fy, w * 0.15, footH * 0.52, 0, Math.PI, TAU); g.closePath(); g.fillStyle = TOK.ochre; g.fill(); g.stroke();
        }
      }
      // the body: a ticket stood on end (notches on its long edges, a stub at the top)
      const nr = w * 0.13, ny = y0 + (y1 - y0) * 0.5, sy = y0 + Math.min(w * 1.15, (y1 - y0) * 0.3), hw = w / 2, r = w * 0.12;
      const path = () => {
        g.beginPath(); g.moveTo(-hw + r, y0); g.lineTo(hw - r, y0); g.arcTo(hw, y0, hw, y0 + r, r);
        g.lineTo(hw, sy - nr * 0.45); g.arc(hw, sy, nr * 0.45, -Math.PI / 2, Math.PI / 2, true);
        g.lineTo(hw, y1 - r); g.arcTo(hw, y1, hw - r, y1, r); g.lineTo(nr, y1); g.arc(0, y1, nr, 0, Math.PI, true);
        g.lineTo(-hw + r, y1); g.arcTo(-hw, y1, -hw, y1 - r, r);
        g.lineTo(-hw, sy + nr * 0.45); g.arc(-hw, sy, nr * 0.45, Math.PI / 2, -Math.PI / 2, true);
        g.lineTo(-hw, y0 + r); g.arcTo(-hw, y0, -hw + r, y0, r); g.closePath();
      };
      path(); g.fillStyle = paperC; g.fill();
      g.save(); path(); g.clip();
      g.strokeStyle = print; g.lineWidth = Math.max(1.6, lw * 0.8); g.setLineDash([w * 0.1, w * 0.1]); seg(g, -hw + 6, sy, hw - 6, sy); g.setLineDash([]);
      g.fillStyle = print;
      const word = o.text === undefined ? 'RELIEF' : o.text, fs = w * 0.5;
      if (word && fs >= 20 && y1 - sy > fs * 6) {   // the word down the bar, read from the side like a ticket's
        g.save(); g.translate(fs * 0.34, sy + (y1 - sy) * 0.5); g.rotate(-Math.PI / 2); g.font = `400 ${fs}px ${SERIF}`; ls(g, fs * 0.09); g.textAlign = 'center'; g.textBaseline = 'alphabetic'; g.fillText(String(word), 0, 0); ls(g, 0); g.restore();
      } else if (y1 - sy > w * 2) g.fillRect(-w * 0.1, sy + (y1 - sy) * 0.22, w * 0.2, (y1 - sy) * 0.56);
      for (let k = 0; k < 5; k++) g.fillRect(-hw + w * 0.2 + k * w * 0.13, y0 + (sy - y0) * 0.3, w * 0.06, (sy - y0) * 0.4);
      g.restore();
      path(); g.strokeStyle = ink; g.lineWidth = lw; g.stroke();
      g.restore();
      out.push({ x: bx, top: y0, floor: fy, rect: { x: bx - hw, y: y0, w, h: y1 - y0 }, foot: { x: bx, y: fy } });
    });
    g.restore();
    const gaps = []; for (let i = 0; i + 1 < xs.length; i++) gaps.push({ x: xs[i] + w / 2, w: xs[i + 1] - xs[i] - w, cx: (xs[i] + xs[i + 1]) / 2 });
    return { bars: out, gaps, w };
  }

  // ================================================================== THE RELIEF MACHINE
  // A small model in machine units (1 unit = s px): x across, y up, z towards its front. Seen from a little above
  // (screen y = -y + KE * depth), turned about its upright axis. Flat faces, two tones each of enamel and brass.
  const KE = 0.26, YAW0 = 58;
  const LIGHT = [-0.75, 0.5, 0.45];
  function bez(A, C, B, n) { const out = []; for (let i = 0; i <= n; i++) { const t = i / n, a = (1 - t) * (1 - t), b = 2 * (1 - t) * t, c = t * t; out.push([a * A[0] + b * C[0] + c * B[0], a * A[1] + b * C[1] + c * B[1]]); } return out; }
  const ROOF = bez([-32, 76], [-2, 104], [34, 74], 10), LIDARC = bez([-35, 78.8], [-2, 107.6], [37, 76.8], 10);
  const BODY_PROF = [{ z: -32, y: 13, tag: 'back' }]
    .concat(ROOF.slice(0, -1).map((p, i) => ({ z: p[0], y: p[1], tag: 'roof', skip: true, soft: i > 0 })))
    .concat([{ z: 34, y: 74, tag: 'brow' }, { z: 35, y: 47, tag: 'under' }, { z: 15, y: 47, tag: 'throat' }, { z: 15, y: 30, tag: 'tray' },
      { z: 39, y: 30, tag: 'lip' }, { z: 39, y: 25.5, tag: 'under' }, { z: 34, y: 25.5, tag: 'lower' }, { z: 34, y: 13, tag: 'bottom', skip: true }]);
  const LID_PROF = [{ z: -35, y: 75.2, tag: 'rim' }]
    .concat(LIDARC.slice(0, -1).map((p, i) => ({ z: p[0], y: p[1], tag: 'top', soft: i > 0 })))
    .concat([{ z: 37, y: 76.8, tag: 'rim' }, { z: 37, y: 73.2, tag: 'in', skip: true }])
    .concat(ROOF.slice().reverse().map(p => ({ z: p[0], y: p[1], tag: 'in', skip: true, soft: true })));
  const PLINTH_PROF = [{ z: -37, y: 7, tag: 'side' }, { z: -37, y: 13, tag: 'top' }, { z: 41, y: 13, tag: 'side' }, { z: 41, y: 7, tag: 'bottom', skip: true }];
  const M = {
    bx: 34, feet: [[-32, -30], [32, -30], [-32, 34], [32, 34]], footH: 7,
    sh: [-39, 68, 22], L1: 40, L2: 34, LH: 11,
    slot: { cx: 10, x: 9, y: 31.6, z: 15 }, tk: { len: 30, w: 15, y: 30.9 },
    die: { x: 12, z: 29, r: 5.2, up: 41.5, down: 31.6 },
    win: { z: -8, y: 38, r: 12.5 }, door: { z0: -28, z1: 11, y0: 17, y1: 73 },
    hatch: { x0: -15, x1: 15, y0: 23, y1: 53 }, crown: { z: -0.5, y: 92.6 }, top: 93,
  };
  const POSES = {   // degrees, in the machine's own frame (az 0 = its front, 90 = its +x side; el 0 = level, 90 = up)
    rest: { az1: -6, el1: 104, az2: 24, el2: -14, azh: 24, elh: -70, open: 0 },
    rise: { az1: -4, el1: 100, az2: 6, el2: 16, azh: 6, elh: -4, open: 0 },
  };
  function camOf(yaw, f) {
    const c = Math.cos(yaw), s = Math.sin(yaw);
    const C = {
      yaw, f, c, s,
      P(x, y, z) { return [f * (x * c + z * s), -y + KE * (-x * s + z * c)]; },
      D(x, y, z) { return [f * (x * c + z * s), -y + KE * (-x * s + z * c)]; },
      Z(x, z) { return -x * s + z * c; },
      N(nx, ny, nz) { return [f * (nx * c + nz * s), ny, -nx * s + nz * c]; },
      vis(nx, ny, nz) { return ny * KE + (-nx * s + nz * c) > 1e-4; },
      lit(nx, ny, nz) { const n = C.N(nx, ny, nz); return n[0] * LIGHT[0] + n[1] * LIGHT[1] + n[2] * LIGHT[2] > 0.1; },
      toModel(X, Y, zc) { const xc = X * f, y = -Y + KE * zc; return [xc * c - zc * s, y, xc * s + zc * c]; },   // a screen point at camera depth zc
    };
    return C;
  }
  // an extruded profile ((z, y) points, clockwise seen from -x) between x0 and x1 -> faces
  function extrude(cam, prof, x0, x1) {
    const n = prof.length, faces = [], vis = [];
    for (let i = 0; i < n; i++) {
      const a = prof[i], b = prof[(i + 1) % n], dz = b.z - a.z, dy = b.y - a.y, L = Math.hypot(dz, dy) || 1, ny = dz / L, nz = -dy / L;
      vis.push(!a.skip && cam.vis(0, ny, nz));
      faces.push({ kind: 'strip', i, tag: a.tag, nrm: [0, ny, nz], a, b, skip: !!a.skip });
    }
    const out = [];
    for (let i = 0; i < n; i++) {
      if (!vis[i]) continue;
      const F = faces[i], a = F.a, b = F.b, prev = (i + n - 1) % n, next = (i + 1) % n;
      F.pts = [cam.P(x0, a.y, a.z), cam.P(x1, a.y, a.z), cam.P(x1, b.y, b.z), cam.P(x0, b.y, b.z)];
      F.edges = [!a.soft || !vis[prev], true, !b.soft || !vis[next], true];
      F.depth = cam.Z((x0 + x1) / 2, (a.z + b.z) / 2);
      F.lit = cam.lit(F.nrm[0], F.nrm[1], F.nrm[2]);
      out.push(F);
    }
    for (const [xc, nx, tag] of [[x0, -1, 'capL'], [x1, 1, 'capR']]) {
      if (!cam.vis(nx, 0, 0)) continue;
      let cz = 0; for (const p of prof) cz += p.z; cz /= n;
      out.push({ kind: 'cap', tag, x: xc, nrm: [nx, 0, 0], pts: prof.map(p => cam.P(xc, p.y, p.z)), depth: cam.Z(xc, cz), lit: cam.lit(nx, 0, 0), edges: null });
    }
    return out;
  }
  function paintFace(g, F, fill, stroke) {
    g.beginPath(); F.pts.forEach((p, i) => (i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1]))); g.closePath();
    g.fillStyle = fill; g.fill();
    g.save(); g.strokeStyle = fill; g.lineWidth = Math.min(g.lineWidth, 0.8 / devScale(g)); g.stroke(); g.restore();
    if (!stroke) return;
    g.beginPath(); F.pts.forEach((p, i) => (i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1]))); g.closePath();
    g.strokeStyle = stroke;
    if (!F.edges) { g.stroke(); return; }
    for (let i = 0; i < 4; i++) if (F.edges[i]) { const p = F.pts[i], q = F.pts[(i + 1) % 4]; seg(g, p[0], p[1], q[0], q[1]); }
  }
  // the arm: two links and a hand from the shoulder; angles in the machine's frame
  function armDir(az, el) { const a = az * DEG, e = el * DEG; return [Math.cos(e) * Math.sin(a), Math.sin(e), Math.cos(e) * Math.cos(a)]; }
  function armIK(T, elh) {   // grip point T (model) with the hand at elevation elh -> pose (clamped to the reach)
    const S = M.sh, dx = T[0] - S[0], dz = T[2] - S[2], az = Math.atan2(dx, dz) / DEG, r = Math.hypot(dx, dz), h = T[1] - S[1];
    let wr = r - M.LH * Math.cos(elh * DEG), wh = h - M.LH * Math.sin(elh * DEG), d = Math.hypot(wr, wh);
    const dMax = M.L1 + M.L2 - 0.8, dMin = Math.abs(M.L1 - M.L2) + 3, d2 = cl(d, dMin, dMax);
    if (d > 1e-6 && d2 !== d) { wr *= d2 / d; wh *= d2 / d; }
    const base = Math.atan2(wh, wr), A = Math.acos(cl((M.L1 * M.L1 + d2 * d2 - M.L2 * M.L2) / (2 * M.L1 * d2), -1, 1));
    const el1 = base + A, el2 = Math.atan2(wh - M.L1 * Math.sin(el1), wr - M.L1 * Math.cos(el1));
    return { az1: az, el1: el1 / DEG, az2: az, el2: el2 / DEG, azh: az, elh, reached: d2 === d };
  }
  const lerpAng = (a, b, u) => { let d = ((b - a + 540) % 360) - 180; return a + d * u; };
  function blendPose(A, B, u) { const o = {}; for (const k of ['az1', 'el1', 'az2', 'el2', 'azh', 'elh']) o[k] = lerpAng(A[k], B[k], u); o.open = lerp(A.open || 0, B.open || 0, u); return o; }
  function capsule(g, a, b, w, fill, ink, lw) {
    g.save(); g.lineCap = 'round';
    g.strokeStyle = ink; g.lineWidth = w + 2 * lw; seg(g, a[0], a[1], b[0], b[1]);
    g.strokeStyle = fill; g.lineWidth = w; seg(g, a[0], a[1], b[0], b[1]);
    g.restore();
  }
  function disc(g, p, r, fill, ink) { g.beginPath(); g.arc(p[0], p[1], r, 0, TAU); g.fillStyle = fill; g.fill(); g.strokeStyle = ink; g.stroke(); }

  function machine(g, x, y, s, o) {
    o = o || {}; s = s || 1;
    const f = (o.facing || 1) < 0 ? -1 : 1, turn = o.turn == null ? 0 : +o.turn, d12 = D2(o.t);
    const yawDeg = o.yaw != null ? +o.yaw : (turn <= 1 ? YAW0 * (1 - turn) : -180 * (turn - 1));
    const cam = camOf(yawDeg * DEG, f);
    const tension = cl01(o.tension), casing = cl01(o.casing), hatch = cl01(o.hatch), stamp = cl01(o.stamp), print = cl01(o.print);
    const posture = o.posture != null ? cl(+o.posture, -1, 1) : tension * 0.9;
    // ---- posture: stretch (tense) or sag, a lean, the shuffle's rock
    const sq = o.squeak != null && o.squeak > 0 && o.squeak < 1 ? 1 - 0.03 * Math.sin(o.squeak * Math.PI) : 1;
    const sy = (1 + 0.032 * posture) * (o.squash || 1) * sq, sx = 1 - 0.55 * (sy - 1);
    let rock = 0, pivot = 0;
    if (o.shuffle != null) {
      const ph = +o.shuffle, i = Math.floor(ph), fr = ph - i, dir = (o.dir || 1) < 0 ? -1 : 1, lead = i % 2 === 0;
      rock = Math.sin(fr * Math.PI) * 0.045 * (lead ? -dir : dir); pivot = (lead ? -dir : dir) * 30;
    }
    const lean = o.lean || 0;
    const m = new DOMMatrix().translate(x, y).translate(pivot * s, 0).rotate(rock / DEG).translate(-pivot * s, 0).multiply(new DOMMatrix([1, 0, -lean, 1, 0, 0])).scale(s * sx, s * sy);
    g.save(); g.transform(m.a, m.b, m.c, m.d, m.e, m.f);
    g.lineCap = 'round'; g.lineJoin = 'round';
    const px = devScale(g), lwIn = o.lw != null ? o.lw : K.LW, lw = Math.min(lwIn * (px / s), 0.95 + 0.8 * px) / px;   // in machine units; thinner when it is small on screen
    const tkU = 30 / TK.w;   // machine units per ticket unit
    const LOD = px >= 2.2, big = px >= 3.4;
    g.lineWidth = lw;
    const ink = col(o.ink, 'ink'), edge = col(o.line, 'line'), E1 = col(o.enamel, 'forest'), E0 = col(o.enamelShade, 'forestDeep'), B1 = TOK.ochre, B0 = TOK.ochreDeep, dark = col(o.dark, 'ink');
    const A = {};   // anchors, in machine units (screen: x right, y down from the base centre)

    // ---- the arm's pose
    const armName = o.arm || 'rest', u = o.u == null ? 1 : cl01(o.u), fromName = o.from || 'rest';
    const shCam = { z: cam.Z(M.sh[0], M.sh[2]) };
    const inv = m.inverse();
    const toModelPt = p => { const q = inv.transformPoint(new DOMPoint(pt(p).x, pt(p).y)); return cam.toModel(q.x, q.y, shCam.z); };
    const tkEnd = pr => [M.slot.cx, M.tk.y + 0.8, M.slot.z + (M.tk.len - 2) * pr - 2.4];
    function poseOf(name, isTarget) {
      if (POSES[name]) return Object.assign({}, POSES[name]);
      if (name === 'take') return Object.assign(armIK(tkEnd(Math.max(print, 0.5)), -38), { open: isTarget ? (u < 0.75 ? 1 : (1 - u) * 4) : 0 });
      if (name === 'offer' || name === 'wait') {
        let T;
        if (o.to) T = toModelPt(o.to);
        else T = cam.toModel(cam.P(M.sh[0], 0, M.sh[2])[0] + f * 66, -54, shCam.z);
        const P = armIK(T, 9); P.open = 0;
        if (name === 'wait' && o.t != null) { const k = d12 % 30; if (k === 1 || k === 2) P.elh -= 7; if (k === 2) P.el2 -= 2; }
        return P;
      }
      if (name === 'tuck') {
        let T;
        if (o.to) T = toModelPt(o.to);
        else T = cam.toModel(cam.P(M.sh[0], 0, M.sh[2])[0] + f * 22, 9, shCam.z);
        return Object.assign(armIK(T, -80), { open: 0 });
      }
      if (name === 'offerUs') {
        const sp = cam.P(M.sh[0], 0, M.sh[2]);
        const T = cam.toModel(sp[0] + f * 36, -30 + KE * (shCam.z + 50), shCam.z + 50);
        return Object.assign(armIK(T, 70), { open: 0 });
      }
      throw new Error('POPW.ep02.machine: arm is rest | take | offer | offerUs | tuck | rise | wait');
    }
    const pose = u >= 1 ? poseOf(armName, true) : blendPose(poseOf(fromName, false), poseOf(armName, true), u);
    if (o.grip != null) pose.open = cl01(o.grip);
    const S3 = M.sh, d1 = armDir(pose.az1, pose.el1), d2 = armDir(pose.az2, pose.el2), dh = armDir(pose.azh, pose.elh);
    const E3 = [S3[0] + d1[0] * M.L1, S3[1] + d1[1] * M.L1, S3[2] + d1[2] * M.L1];
    const W3 = [E3[0] + d2[0] * M.L2, E3[1] + d2[1] * M.L2, E3[2] + d2[2] * M.L2];
    const G3 = [W3[0] + dh[0] * M.LH, W3[1] + dh[1] * M.LH, W3[2] + dh[2] * M.LH];
    const Sp = cam.P(S3[0], S3[1], S3[2]), Ep = cam.P(E3[0], E3[1], E3[2]), Wp = cam.P(W3[0], W3[1], W3[2]);
    const wz = cam.Z(W3[0], W3[2]), gz = cam.Z(G3[0], G3[2]), persp = cl(1 + 0.0058 * gz, 0.82, 1.5);
    let hv = cam.D(dh[0], dh[1], dh[2]); const hl = Math.hypot(hv[0], hv[1]);
    const usPose = armName === 'offerUs' ? u : fromName === 'offerUs' ? 1 - u : 0;
    if (hl < 0.25) hv = [0, -1]; else hv = [hv[0] / hl, hv[1] / hl];
    const handAng = Math.atan2(hv[1], hv[0]), handLen = M.LH * persp;
    const Gp = [Wp[0] + hv[0] * handLen, Wp[1] + hv[1] * handLen];
    const holdDefault = { offer: 1, offerUs: 1, tuck: 1, wait: 1, rise: 1 }[armName] ? true : false;
    const holding = o.hold != null ? !!o.hold : holdDefault;
    const fromTake = holding && fromName === 'take' && u < 1;

    // ---- pieces behind and under the body
    const footPts = M.feet.map(([fx, fz]) => ({ p: cam.P(fx, 0, fz), z: cam.Z(fx, fz) })).sort((a, b) => a.z - b.z);
    for (const F of footPts) {
      const X = F.p[0], Y = F.p[1];
      g.fillStyle = B0; g.strokeStyle = ink; g.beginPath(); g.rect(X - 2.6, Y - M.footH - 1, 5.2, M.footH - 1); g.fill(); g.stroke();
      g.beginPath(); g.ellipse(X, Y, 5.4, 3.9, 0, Math.PI, TAU); g.closePath(); g.fillStyle = B1; g.fill(); g.stroke();
    }
    const armBehind = shCam.z < -2;
    const doorOpenL = casing > 0, capLvis = cam.vis(-1, 0, 0), backVis = cam.vis(0, 0, -1);

    function drawDoorLeaf(hinge, dir0, w, y0, y1, ang, outer, drawOuter, drawInner) {
      // hinge {x, z}; dir0 the closed leaf's direction (unit, in x-z); it swings by ang about the upright hinge, outwards
      const ca = Math.cos(ang), sa = Math.sin(ang), ux = dir0[0] * ca + outer[0] * sa, uz = dir0[1] * ca + outer[1] * sa;
      const nx = outer[0] * ca - dir0[0] * sa, nz = outer[1] * ca - dir0[1] * sa;   // the leaf's outer normal now
      const F = { o: cam.P(hinge.x, 0, hinge.z), u: cam.D(ux, 0, uz), v: [0, -1] };
      const seesOuter = cam.vis(nx, 0, nz);
      onPlane(g, F, gg => gg.roundRect(0, y0, w, y1 - y0, 2.5));
      return { F, seesOuter, lit: cam.lit(seesOuter ? nx : -nx, 0, seesOuter ? nz : -nz), w, y0, y1, drawOuter, drawInner };
    }
    // the casing door (the -x side panel, hinged at its back edge) and the hatch door (the back, hinged at its +x edge)
    const D = M.door, H = M.hatch;
    function casingLeaf() {
      const L = drawDoorLeaf({ x: -M.bx, z: D.z0 }, [0, 1], D.z1 - D.z0, D.y0, D.y1, casing * 112 * DEG, [-1, 0]);
      fillStroke(g, L.seesOuter ? (L.lit ? E1 : E0) : E0, edge);
      // the window in the leaf (glass: you see through it when the door stands open)
      const wz0 = M.win.z - D.z0;
      onPlane(g, L.F, gg => gg.arc(wz0, M.win.y, M.win.r + 2.6, 0, TAU)); fillStroke(g, B1, ink);
      onPlane(g, L.F, gg => gg.arc(wz0, M.win.y, M.win.r, 0, TAU)); fillStroke(g, casing > 0.5 ? E0 : dark, ink);
      if (LOD) { onPlane(g, L.F, gg => { gg.moveTo(D.z1 - D.z0 - 4, 40); gg.lineTo(D.z1 - D.z0 - 4, 50); }); g.save(); g.lineWidth = lw * 2.2; g.strokeStyle = B1; g.stroke(); g.restore(); }
    }
    function hatchLeaf() {
      const L = drawDoorLeaf({ x: H.x1 + 1.5, z: -32 }, [-1, 0], H.x1 - H.x0 + 3, H.y0 - 1.5, H.y1 + 1.5, hatch * 118 * DEG, [0, -1]);
      fillStroke(g, L.seesOuter ? (L.lit ? B1 : B0) : B0, ink);
      if (L.seesOuter && LOD) {
        onPlane(g, L.F, gg => gg.roundRect(3.5, H.y0 + 2, H.x1 - H.x0 - 4, H.y1 - H.y0 - 4, 1.5)); g.save(); g.lineWidth = lw * 0.8; g.strokeStyle = B0; g.stroke(); g.restore();
        onPlane(g, L.F, gg => gg.arc(H.x1 - H.x0 - 3.5, (H.y0 + H.y1) / 2, 1.9, 0, TAU)); fillStroke(g, B0, ink);
      }
    }
    if (doorOpenL && !capLvis) casingLeaf();
    if (!backVis && hatch > 0) hatchLeaf();
    if (armBehind) drawArm();

    // ---- the plinth
    for (const F of extrude(cam, PLINTH_PROF, -39, 39).sort((a, b) => a.depth - b.depth)) paintFace(g, F, F.tag === 'top' || F.lit ? B1 : B0, ink);

    // ---- the body
    const body = extrude(cam, BODY_PROF, -M.bx, M.bx);
    const inThroat = F => F.tag === 'throat' || F.tag === 'tray';
    const enamel = F => (F.lit ? E1 : E0);
    const fx = { o: cam.P(0, 0, 0), u: cam.D(1, 0, 0), v: [0, -1] };   // a frame for any plane facing front or back: (x, y) at depth z via plZ
    const plZ = z => ({ o: cam.P(0, 0, z), u: fx.u, v: fx.v });
    const plX = xc => ({ o: cam.P(xc, 0, 0), u: cam.D(0, 0, 1), v: [0, -1] });   // a side plane: (z, y)
    const plY = yc => ({ o: cam.P(0, yc, 0), u: cam.D(1, 0, 0), v: cam.D(0, 0, 1) });   // a level plane: (x, z)
    // the throat first: its back wall with the slot, the tray with its brass plate, the seal die
    for (const F of body.filter(inThroat)) {
      paintFace(g, F, F.tag === 'throat' ? E0 : enamel(F), edge);
      if (F.tag === 'throat') {
        onPlane(g, plZ(15), gg => gg.roundRect(M.slot.cx - M.slot.x - 2.6, M.tk.y - 1.2, 2 * M.slot.x + 5.2, 5.4, 1.4)); fillStroke(g, B1, ink);
        onPlane(g, plZ(15), gg => gg.rect(M.slot.cx - M.slot.x, M.tk.y + 0.2, 2 * M.slot.x, 2.2)); fillStroke(g, dark, null);
      } else {
        onPlane(g, plY(30), gg => gg.rect(M.slot.cx - 13, 15.2, 26, 23.8)); fillStroke(g, B1, ink);
      }
    }
    if (cam.vis(0, 0, 1) || cam.vis(0, 1, 0)) {   // the seal die on its rod, under the brow
      const yd = lerp(M.die.up, M.die.down, stamp), c = cam.P(M.die.x, yd, M.die.z), top = cam.P(M.die.x, 46, M.die.z), r = M.die.r, ry = r * KE * 1.15, hgt = 3.6;
      g.save(); g.strokeStyle = ink; g.lineWidth = lw * 2 + 1.7; seg(g, top[0], top[1], c[0], c[1] - hgt); g.strokeStyle = B0; g.lineWidth = 1.7; seg(g, top[0], top[1], c[0], c[1] - hgt); g.restore();
      g.beginPath(); g.moveTo(c[0] - r, c[1] - hgt); g.lineTo(c[0] - r, c[1]); g.ellipse(c[0], c[1], r, ry, 0, Math.PI, 0, true); g.lineTo(c[0] + r, c[1] - hgt); g.closePath(); fillStroke(g, B0, ink);
      g.beginPath(); g.ellipse(c[0], c[1] - hgt, r, ry, 0, 0, TAU); fillStroke(g, B1, ink);
      A.die = { x: c[0], y: c[1] };
    }
    const decor = {
      capL(F) {   // the side with the gear window; the whole panel is the casing door
        const P = plX(-M.bx), W = M.win;
        if (casing > 0) {   // the works: gear, pinion, mainspring, tension needle
          onPlane(g, P, gg => gg.roundRect(D.z0, D.y0, D.z1 - D.z0, D.y1 - D.y0, 2.5)); fillStroke(g, dark, edge);
          works(P);
        } else {
          onPlane(g, P, gg => gg.roundRect(D.z0, D.y0, D.z1 - D.z0, D.y1 - D.y0, 2.5)); g.save(); g.lineWidth = lw * 0.8; fillStroke(g, null, edge); g.restore();
          onPlane(g, P, gg => gg.arc(W.z, W.y, W.r + 2.6, 0, TAU)); fillStroke(g, B1, ink);
          onPlane(g, P, gg => gg.arc(W.z, W.y, W.r, 0, TAU)); fillStroke(g, dark, ink);
          g.save(); onPlane(g, P, gg => gg.arc(W.z, W.y, W.r - 0.4, 0, TAU)); g.clip();
          gearOn(P, W.z, W.y, 10.4, gearA()); g.restore();
          onPlane(g, P, gg => gg.arc(W.z, W.y, W.r, 0, TAU)); fillStroke(g, null, ink);
          if (LOD) {   // a hinge pair at the back edge, a small pull at the front edge
            for (const yy of [26, 64]) { onPlane(g, P, gg => gg.rect(D.z0 - 1.6, yy - 3, 3.2, 6)); fillStroke(g, B1, ink); }
            onPlane(g, P, gg => { gg.moveTo(D.z1 - 4, 40); gg.lineTo(D.z1 - 4, 50); }); g.save(); g.lineWidth = lw * 2.2; g.strokeStyle = B1; g.stroke(); g.restore();
          }
          if (big && F.lit) sheen(P, -22, 66, 9);
        }
        // the shoulder boss
        onPlane(g, P, gg => gg.arc(M.sh[2], M.sh[1], 6.4, 0, TAU)); fillStroke(g, B0, ink);
      },
      capR() {   // the plain side: louvres and a blank maker's plate
        const P = plX(M.bx);
        if (LOD) {
          g.save(); g.lineWidth = lw * 1.5; g.strokeStyle = edge;
          for (const yy of [62, 55, 48, 41]) { onPlane(g, P, gg => { gg.moveTo(-18, yy); gg.lineTo(8, yy); }); g.stroke(); }
          g.restore();
        }
        onPlane(g, P, gg => gg.roundRect(-16, 20, 22, 9, 1.2)); fillStroke(g, B1, ink);
        if (big) { g.save(); g.lineWidth = lw * 0.7; g.strokeStyle = B0; for (const yy of [23, 26]) { onPlane(g, P, gg => { gg.moveTo(-13, yy); gg.lineTo(yy === 23 ? 3 : -2, yy); }); g.stroke(); } g.restore(); }
      },
      brow(F) {   // the front panel: a brass pin-stripe, nothing else (there is no coin slot)
        if (big && F.lit) sheen(plZ(34.5), 8, 67, 9);
      },
      back() {   // the inspection hatch
        const P = plZ(-32);
        onPlane(g, P, gg => gg.roundRect(H.x0 - 3, H.y0 - 3, H.x1 - H.x0 + 6, H.y1 - H.y0 + 6, 3)); fillStroke(g, B1, ink);
        onPlane(g, P, gg => gg.rect(H.x0, H.y0, H.x1 - H.x0, H.y1 - H.y0)); fillStroke(g, dark, ink);
        if (hatch > 0) {
          // one square button on a small brass plate
          const b = o.button || {}, bs = 12, pr = cl01(b.press), bc = col(b.colour, 'cream'), cy = (H.y0 + H.y1) / 2 - 1;
          onPlane(g, P, gg => gg.roundRect(-bs / 2 - 3.5, cy - bs / 2 - 3.5, bs + 7, bs + 7, 1.5)); fillStroke(g, B0, ink);
          onPlane(g, P, gg => gg.rect(-bs / 2, cy - bs / 2 - 2.2, bs, bs + 2.2)); fillStroke(g, col(b.side, 'soft'), ink);
          onPlane(g, P, gg => gg.rect(-bs / 2, cy - bs / 2 - pr * 1.8, bs, bs)); fillStroke(g, bc, ink);
          const c0 = cam.P(0, cy - pr * 1.8, -32);
          A.button = { x: c0[0], y: c0[1], w: bs * Math.abs(fx.u[0]), h: bs };
        }
        const c1 = cam.P(0, (H.y0 + H.y1) / 2, -32);
        A.hatch = { x: c1[0], y: c1[1], w: (H.x1 - H.x0) * Math.abs(fx.u[0]), h: H.y1 - H.y0 };
      },
    };
    function sheen(P, a, b, len) {   // two short cream ticks: gloss on the enamel
      g.save(); g.lineWidth = lw * 1.2; g.strokeStyle = edge;
      onPlane(g, P, gg => { gg.moveTo(a, b); gg.lineTo(a + len, b - len * 0.0); gg.moveTo(a, b - 4); gg.lineTo(a + len * 0.45, b - 4); }); g.stroke(); g.restore();
    }
    function gearA() { const st = o.gear === true ? d12 : (+o.gear || 0); return st * (TAU / 10) / 2; }
    function gearOn(P, cx, cy, r, a) { onPlane(g, P, gg => gearPath(gg, cx, cy, r, 10, a, { holes: 5, depth: 0.27, holeR: 0.15, boreR: 0.13 })); g.fillStyle = B1; g.fill('evenodd'); g.strokeStyle = ink; g.stroke(); }
    function works(P) {
      const W = M.win, a = gearA();
      g.save(); onPlane(g, P, gg => gg.roundRect(D.z0, D.y0, D.z1 - D.z0, D.y1 - D.y0, 2.5)); g.clip();
      gearOn(P, W.z, W.y, 10.4, a);
      onPlane(g, P, gg => gearPath(gg, W.z + 12.6, W.y + 7.6, 5.6, 5, -a * 2 + 0.42, { holes: 0, depth: 0.32, boreR: 0.2 })); g.fillStyle = B0; g.fill('evenodd'); g.strokeStyle = ink; g.stroke();
      // the mainspring: a flat coil that winds tight as the tension rises
      const sx0 = -15, sy0 = 59, turns = lerp(2.3, 5.2, tension), R = lerp(10.5, 7.2, tension);
      onPlane(g, P, gg => gg.arc(sx0, sy0, 11.6, 0, TAU)); fillStroke(g, E0, B0);
      onPlane(g, P, gg => { for (let i = 0; i <= 120; i++) { const q = i / 120, an = q * turns * TAU + 0.6, rad = 1.2 + (R - 1.2) * q; const X = sx0 + Math.cos(an) * rad, Y = sy0 + Math.sin(an) * rad; if (!i) gg.moveTo(X, Y); else gg.lineTo(X, Y); } });
      g.save(); g.lineWidth = lw * 1.25; g.strokeStyle = B1; g.stroke(); g.restore();
      onPlane(g, P, gg => gg.arc(sx0, sy0, 1.8, 0, TAU)); fillStroke(g, B1, ink);
      // the needle on its arc of ticks (no numbers)
      const nx = 1.5, ny = 56, na = lerp(205, 335, tension) * DEG;   // from low left up and over to the right
      g.save(); g.lineWidth = lw * 0.9; g.strokeStyle = edge;
      onPlane(g, P, gg => gg.arc(nx, ny, 11, 20 * DEG, 160 * DEG)); g.stroke();
      for (let i = 0; i <= 4; i++) { const an = (205 + i * 32.5) * DEG; onPlane(g, P, gg => { gg.moveTo(nx + Math.cos(an) * 11, ny - Math.sin(an) * 11); gg.lineTo(nx + Math.cos(an) * 13.4, ny - Math.sin(an) * 13.4); }); g.stroke(); }
      g.restore();
      onPlane(g, P, gg => { gg.moveTo(nx, ny); gg.lineTo(nx + Math.cos(na) * 10, ny - Math.sin(na) * 10); }); g.save(); g.lineWidth = lw * 1.5; g.strokeStyle = B1; g.stroke(); g.restore();
      onPlane(g, P, gg => gg.arc(nx, ny, 1.7, 0, TAU)); fillStroke(g, B1, ink);
      g.restore();
    }
    for (const F of body.filter(F => !inThroat(F)).sort((a, b) => a.depth - b.depth)) {
      paintFace(g, F, enamel(F), edge);
      if (decor[F.tag]) decor[F.tag](F);
    }
    // ---- the brass lid, and the paper slot in its crown
    {
      const lid = extrude(cam, LID_PROF, -36, 36).sort((a, b) => a.depth - b.depth);
      for (const F of lid) if (F.tag === 'top') paintFace(g, F, E1, edge);
      for (const F of lid) if (F.tag !== 'top') paintFace(g, F, F.lit ? B1 : B0, ink);
    }
    {
      const P = plY(M.crown.y), cz = M.crown.z;
      onPlane(g, P, gg => gg.roundRect(-16, cz - 3.4, 32, 6.8, 2.4)); fillStroke(g, B0, ink);
      onPlane(g, P, gg => gg.rect(-12.5, cz - 1, 25, 2)); fillStroke(g, dark, null);
      const c = cam.P(0, M.crown.y, cz); A.feed = { x: c[0], y: c[1] };
    }
    // ---- paper going in at the top (feed 0 = all of it still above, 1 = gone)
    if (o.feed != null && o.feed < 1) {
      const fd = cl01(o.feed), len = o.feedLen || 70, vis = len * (1 - fd), hw = 11.5, P = { o: cam.P(0, M.crown.y, M.crown.z), u: cam.D(1, 0, 0), v: [0, -1] };
      onPlane(g, P, gg => gg.rect(-hw, 0, 2 * hw, vis)); fillStroke(g, TOK.paper, ink);
      const wave = typeof o.feedWave === 'function' ? o.feedWave : q => 0.45 - 1.5 * wpLevel(q * 13 + 330, WPAT);
      onPlane(g, P, gg => { for (let i = 0; i <= 60; i++) { const v = vis * i / 60, q = v + fd * len, X = cl(wave(q), -1, 1) * hw * 0.78; if (!i) gg.moveTo(X, v); else gg.lineTo(X, v); } });
      g.save(); g.lineWidth = lw * 0.9; g.strokeStyle = TOK.ink; g.stroke(); g.restore();
      const tp = cam.P(0, M.crown.y + vis, M.crown.z); A.feedTop = { x: tp[0], y: tp[1] };
    }
    if (doorOpenL && capLvis) casingLeaf();
    if (backVis) hatchLeaf();

    // ---- the ticket coming out of the slot (flat on the tray), unless the arm has just taken it
    function flatFrame(pr) {
      const zc = M.slot.z + (M.tk.len - 2) * pr - M.tk.len / 2;
      let U = cam.D(0, 0, tkU), V = cam.D(-tkU, 0, 0), flip = 1;
      if (U[0] * V[1] - U[1] * V[0] < 0) V = [-V[0], -V[1]];
      if (U[0] < 0) { U = [-U[0], -U[1]]; V = [-V[0], -V[1]]; flip = -1; }
      return { o: cam.P(M.slot.cx, M.tk.y, zc), u: U, v: V, flip, zc };
    }
    function drawTicketIn(F, clipFrom) {
      g.save(); g.transform(F.u[0], F.u[1], F.v[0], F.v[1], F.o[0], F.o[1]);
      if (clipFrom != null) { g.beginPath(); if (F.flip > 0) g.rect(clipFrom, -TK.h, TK.w * 2, TK.h * 2); else g.rect(-TK.w * 2 - clipFrom, -TK.h, TK.w * 2, TK.h * 2); g.clip(); }
      ticketFace(g, Object.assign({ ink: o.ink }, o.ticket || {}), lw / Math.hypot(F.u[0], F.u[1]) * 0.9, devScale(g));
      g.restore();
    }
    if (print > 0 && !fromTake && !(holding && fromName === 'take')) {
      const F = flatFrame(print);
      drawTicketIn(F, (M.slot.z - F.zc) / tkU);
      const e = cam.P(M.slot.cx, M.tk.y, M.slot.z + (M.tk.len - 2) * print - M.tk.len / 2); A.printed = { x: e[0], y: e[1] };
    }
    if (!armBehind) drawArm();

    function drawArm() {
      const order = wz >= shCam.z;   // the hand is nearer than the shoulder: draw outwards
      const upper = () => capsule(g, Sp, Ep, 6.2, B1, ink, lw), fore = () => capsule(g, Ep, Wp, 4.8, B1, ink, lw);
      const jS = () => { disc(g, Sp, 4.6, B1, ink); if (LOD) disc(g, Sp, 1.5, B0, ink); }, jE = () => { disc(g, Ep, 3.9, B1, ink); if (LOD) disc(g, Ep, 1.2, B0, ink); };
      if (order) { upper(); jS(); fore(); jE(); hand(); } else { hand(); fore(); jE(); upper(); jS(); }
    }
    function fingerPath(gg, rootY, ang) {
      gg.save(); gg.translate(4.6, rootY); gg.rotate(ang);
      gg.beginPath(); gg.moveTo(0, -1.45); gg.lineTo(6.6, -1.0); gg.quadraticCurveTo(8.3, 0, 6.6, 1.0); gg.lineTo(0, 1.45); gg.closePath();
      gg.restore();
    }
    function hand() {
      const open = cl01(pose.open), inA = (holding ? 0.2 : 0.235) - open * 0.5;
      const draw = (which) => {
        g.save(); g.translate(Wp[0], Wp[1]); g.rotate(handAng); g.scale(persp, persp * (Math.cos(handAng) < 0 ? -1 : 1));
        g.lineWidth = lw / persp;
        if (which === 'back') { fingerPath(g, 1.9, -inA); fillStroke(g, B0, ink); }
        else {
          g.beginPath(); g.roundRect(-0.6, -3.5, 6.2, 7, 1.8); fillStroke(g, B1, ink);
          fingerPath(g, -1.9, inA); fillStroke(g, B1, ink);
          g.beginPath(); g.arc(0, 0, 3.1, 0, TAU); fillStroke(g, B1, ink); if (LOD) { g.beginPath(); g.arc(0, 0, 1.0, 0, TAU); fillStroke(g, B0, ink); }
        }
        g.restore();
      };
      draw('back');
      if (holding) heldTicket(true); else if (holdDefault) heldTicket(false);   // hold: false still gives where the ticket was
      draw('front');
    }
    function heldTicket(drawIt) {
      // billboard: its face to us; held by one end ('end') or, for offerUs, by its lower edge
      const sc = tkU * persp;
      const up = [-hv[1], hv[0]];
      let rotE = handAng, flipE = 1; if (Math.cos(rotE) < 0) { rotE -= Math.PI; flipE = -1; }
      const reach = handLen - 1.6 * persp;
      const endC = [Wp[0] + hv[0] * (reach + sc * TK.w / 2), Wp[1] + hv[1] * (reach + sc * TK.w / 2)];
      const usRot = -0.06 * f, usC = [Wp[0] + hv[0] * (reach + sc * TK.h / 2 - 2), Wp[1] + hv[1] * (reach + sc * TK.h / 2 - 2)];
      const C = [lerp(endC[0], usC[0], usPose), lerp(endC[1], usC[1], usPose)], rot = lerp(rotE, usRot, usPose);
      let F = { o: C, u: [Math.cos(rot) * sc, Math.sin(rot) * sc], v: [-Math.sin(rot) * sc, Math.cos(rot) * sc], flip: 1 };
      if (fromTake) {   // it turns up off the tray as the arm lifts it
        const k = 1 - smooth(u * 2), T = flatFrame(Math.max(print, 0.5));
        if (k > 0) F = { o: [lerp(F.o[0], T.o[0], k), lerp(F.o[1], T.o[1], k)], u: [lerp(F.u[0], T.u[0], k), lerp(F.u[1], T.u[1], k)], v: [lerp(F.v[0], T.v[0], k), lerp(F.v[1], T.v[1], k)], flip: 1 };
      }
      if (drawIt) drawTicketIn(F, null);
      const W2 = TK.w / 2, at = (lx, ly) => ({ x: F.o[0] + F.u[0] * lx + F.v[0] * ly, y: F.o[1] + F.u[1] * lx + F.v[1] * ly });
      A.ticket = Object.assign(at(0, 0), { w: TK.w * sc, h: TK.h * sc, rot: Math.atan2(F.u[1], F.u[0]) });
      A.ticketPrint = Object.assign(at(TCX, 2), { w: 250 * sc, h: 64 * sc });
      A.ticketFree = at(flipE > 0 || usPose > 0.5 ? W2 : -W2, 0);
    }
    // ---- a squeak: three short ticks off a joint (they open and close with squeak 0-1); nothing is written
    if (o.squeak != null && o.squeak > 0 && o.squeak < 1) {
      const q = +o.squeak, at = o.squeakAt || (o.shuffle != null ? 'feet' : 'elbow');
      const c = at === 'feet' ? [0, -3] : at === 'shoulder' ? Sp : at === 'hatch' && A.hatch ? [A.hatch.x, A.hatch.y] : at === 'wrist' ? Wp : Ep;
      let dx = c[0], dy = c[1] + 50; const dl = Math.hypot(dx, dy) || 1; dx /= dl; dy /= dl; if (at === 'feet') { dx = (o.dir || 1) < 0 ? 1 : -1; dy = 0; }
      const base = Math.atan2(dy, dx), r0 = (at === 'feet' ? 46 : 8) + 4 * q, len = 5.5 * Math.sin(q * Math.PI);
      g.save(); g.strokeStyle = edge; g.lineWidth = Math.max(lw, 1.5 / px);
      for (const da of [-0.55, 0, 0.55]) { const a = base + da * (at === 'feet' ? 0.5 : 1); seg(g, c[0] + Math.cos(a) * r0, c[1] + Math.sin(a) * r0, c[0] + Math.cos(a) * (r0 + len), c[1] + Math.sin(a) * (r0 + len)); }
      g.restore();
    }
    g.restore();

    // ---- anchors, in page px
    const P2 = (X, Y) => { const q = m.transformPoint(new DOMPoint(X, Y)); return { x: q.x, y: q.y }; };
    const mapR = a => (a ? Object.assign(P2(a.x, a.y), a.w != null ? { w: a.w * s, h: a.h * s } : {}, a.rot != null ? { rot: a.rot } : {}) : null);
    const slotP = cam.P(M.slot.cx, M.slot.y, M.slot.z), trayP = cam.P(M.slot.cx, 30, 30), winP = cam.P(-M.bx, M.win.y, M.win.z), topP = cam.P(0, M.top, 0);
    const out = {
      base: { x, y }, slot: P2(slotP[0], slotP[1]), tray: P2(trayP[0], trayP[1]), feed: mapR(A.feed), feedTop: mapR(A.feedTop),
      tip: P2(Gp[0], Gp[1]), wrist: P2(Wp[0], Wp[1]), elbow: P2(Ep[0], Ep[1]), shoulder: P2(Sp[0], Sp[1]),
      ticket: mapR(A.ticket) || (A.printed ? Object.assign(mapR(A.printed), { w: 30 * s, h: 15 * s, rot: 0, flat: true }) : null),
      ticketPrint: mapR(A.ticketPrint), ticketFree: mapR(A.ticketFree),
      hatch: mapR(A.hatch), button: mapR(A.button), die: mapR(A.die),
      gearWindow: capLvis ? Object.assign(P2(winP[0], winP[1]), { r: M.win.r * s, rx: M.win.r * s * Math.abs(cam.D(0, 0, 1)[0]) }) : null,
      top: P2(topP[0], topP[1]), yaw: yawDeg, facing: f, holding, held: holding, reach: (M.L1 + M.L2 + M.LH) * s,
      box: { x: x - 52 * s, y: y - 104 * s, w: 104 * s, h: 104 * s },
    };
    return out;
  }
  // a walk for the shuffle: u 0-1 over n small steps of `stride` px -> {dx, shuffle} (pass shuffle on; add dx to x)
  machine.walk = function (u, n, stride) {
    n = n || 4; stride = stride == null ? 14 : stride; const ph = cl01(u) * n, i = Math.floor(ph), fr = ph - i;
    return { dx: (i + smooth(fr)) * stride, shuffle: ph >= n ? null : ph, steps: n };
  };

  // ================================================================== THE PHONE
  // Design space 500 x 1000 (s 1 = a 50 x 100 px phone), centre origin. An invented handset: ink body, paper screen, no status bar.
  const PH = { w: 500, h: 1000, r: 60, bz: 22 };
  const SX = -PH.w / 2 + PH.bz, SY = -PH.h / 2 + PH.bz, SW = PH.w - 2 * PH.bz, SH2 = PH.h - 2 * PH.bz;
  const fontOf = (size, wt, it) => `${it ? 'italic ' : ''}${wt || 700} ${size}px ${SANS}`;
  const READ_PX = 21.95;   // LOOK: nothing on screen under 22 px (less a hair for rounding: the ticket's words are 22 px at s 1)
  // a word, or a ruled bar when it would be too small to read (px = device px per design unit)
  function word(g, px, str, x, y, size, o) {
    o = o || {}; g.font = fontOf(size, o.w, o.i); ls(g, o.sp || 0);
    let wd = g.measureText(str).width;
    if (o.max && wd > o.max) { size *= o.max / wd; g.font = fontOf(size, o.w, o.i); wd = o.max; }
    const x0 = o.a === 'center' ? x - wd / 2 : o.a === 'right' ? x - wd : x;
    g.fillStyle = o.c || TOK.ink; g.textAlign = 'left'; g.textBaseline = 'alphabetic';
    if (size * px < READ_PX) g.fillRect(x0, y - size * 0.5, wd, size * 0.34); else g.fillText(str, x0, y);
    ls(g, 0);
    return { w: wd, x0, size };
  }
  function wrapLines(g, str, font, maxW) { g.font = font; const out = []; let cur = ''; for (const wd of str.split(' ')) { const t = cur ? cur + ' ' + wd : wd; if (cur && g.measureText(t).width > maxW) { out.push(cur); cur = wd; } else cur = t; } if (cur) out.push(cur); return out; }
  const lvl = (i, seed) => cl(0.1 + Math.abs(Math.sin(i * 0.83 + seed) * 0.55 + Math.sin(i * 2.17 + seed * 1.9) * 0.3 + jit(i, seed | 0) * 0.5), 0.08, 1);
  function bars(g, x0, x1, cy, amp, n, fn, o) {
    const st = (x1 - x0) / n, bw = st * (o.fat || 0.5); g.save(); g.lineCap = 'round'; g.lineWidth = bw;
    for (let i = 0; i < n; i++) { const v = fn(i); if (v == null) continue; const X = x0 + (i + 0.5) * st, hh = Math.max(0.01, amp * v); g.strokeStyle = (o.u != null && (i + 0.5) / n > o.u) ? o.c0 : o.c1; seg(g, X, cy - hh, X, cy + hh); }
    g.restore();
  }
  function binIcon(g, cx, cy, size, c, lw, open) {   // plain shapes: a tapered tub, two ribs, a lid with a handle
    const w = size * 0.62, h = size * 0.74;
    g.save(); g.strokeStyle = c; g.lineWidth = lw; g.lineCap = 'round'; g.lineJoin = 'round';
    g.beginPath(); g.moveTo(cx - w / 2, cy - h * 0.26); g.lineTo(cx - w * 0.38, cy + h / 2); g.lineTo(cx + w * 0.38, cy + h / 2); g.lineTo(cx + w / 2, cy - h * 0.26); g.stroke();
    for (const d of [-0.13, 0.13]) seg(g, cx + w * d, cy - h * 0.08, cx + w * d * 0.85, cy + h * 0.3);
    g.translate(cx - w * 0.62, cy - h * 0.36); g.rotate(-0.55 * (open || 0));
    seg(g, 0, 0, w * 1.24, 0); g.beginPath(); g.moveTo(w * 0.46, 0); g.lineTo(w * 0.46, -h * 0.13); g.lineTo(w * 0.78, -h * 0.13); g.lineTo(w * 0.78, 0); g.stroke();
    g.restore();
  }
  function arrowIcon(g, cx, cy, size, c, lw) {
    g.save(); g.strokeStyle = c; g.lineWidth = lw; g.lineCap = 'round'; g.lineJoin = 'round';
    seg(g, cx, cy + size * 0.36, cx, cy - size * 0.34);
    g.beginPath(); g.moveTo(cx - size * 0.27, cy - size * 0.06); g.lineTo(cx, cy - size * 0.36); g.lineTo(cx + size * 0.27, cy - size * 0.06); g.stroke(); g.restore();
  }
  const R4 = (x, y, w, h) => ({ x: x + w / 2, y: y + h / 2, w, h });   // a rect anchor, by its centre
  function scrRecorder(g, o, px, lw, d12, A) {
    const st = o.state || 'recording', tiny = px < 0.16, pulse = cl01(o.pulse), playing = st === 'playing';
    const dotOn = o.dot != null ? !!o.dot : (st === 'recording' ? (o.t == null ? true : d12 % 12 < 8) : false);
    const dc = tiny ? [0, -300, 64] : [0, -384, 34];
    if (playing || (st === 'stopped' && o.play)) {   // the play mark in the dot's place (ink: red is for recording only)
      const r = dc[2] * 1.05; g.beginPath(); g.moveTo(dc[0] - r * 0.55, dc[1] - r * 0.85); g.lineTo(dc[0] + r * 0.9, dc[1]); g.lineTo(dc[0] - r * 0.55, dc[1] + r * 0.85); g.closePath();
      g.fillStyle = TOK.ink; g.fill();
    } else {
      g.beginPath(); g.arc(dc[0], dc[1], dc[2] * (1 + 0.24 * pulse), 0, TAU);
      if (dotOn || pulse > 0) { g.fillStyle = TOK.rec; g.fill(); } else { g.strokeStyle = st === 'recording' ? TOK.rec : TOK.soft; g.lineWidth = Math.max(lw, dc[2] * 0.17); g.stroke(); }
    }
    A.dot = { x: dc[0], y: dc[1], r: dc[2] };
    if (playing || st === 'stopped') A.play = { x: dc[0], y: dc[1], r: dc[2] };
    if (!tiny) { g.fillStyle = TOK.rule; rr(g, -58, -326, 116, 14, 7); g.fill(); }   // the timer: unreadable, a ruled bar
    const c = tiny ? { x: -206, y: -190, w: 412, h: 400 } : { x: -206, y: -276, w: 412, h: 384 };
    rr(g, c.x, c.y, c.w, c.h, 28); g.fillStyle = TOK.cream; g.fill(); if (!tiny) { g.strokeStyle = TOK.rule; g.lineWidth = lw; g.stroke(); }
    A.trace = R4(c.x, c.y, c.w, c.h);
    const cy = c.y + c.h / 2, n = tiny ? 7 : 22, x0 = c.x + 24, x1 = c.x + c.w - 24, amp = c.h * 0.4, got = o.u == null ? 1 : cl01(o.u);
    if (st === 'deleted') { g.save(); g.strokeStyle = TOK.rule; g.lineWidth = Math.max(lw * 1.4, 4); g.setLineDash([4, 22]); seg(g, x0, cy, x1, cy); g.restore(); }
    else if (pulse > 0) {   // her pulse: two beats across the card
      g.save(); g.strokeStyle = TOK.ink; g.lineWidth = Math.max(lw * 1.6, 5) * (tiny ? 3 : 1); g.lineJoin = 'round'; g.beginPath(); g.moveTo(x0, cy);
      for (const bx of [-92, 96]) for (const [dx, dy] of [[-62, 0], [-44, -0.1], [-30, 0], [-14, 0], [0, -0.95], [15, 0.5], [27, 0], [46, 0], [60, -0.16], [76, 0]]) g.lineTo(bx + dx, cy + dy * amp * pulse);
      g.lineTo(x1, cy); g.stroke(); g.restore();
    } else {
      const sc = st === 'recording' && o.t != null ? Math.floor(d12 / 2) : 0, f = typeof o.trace === 'function' ? o.trace : null;
      const head = playing ? cl01(o.head) : null;   // playing: the bars before the playhead in ink, after it soft
      bars(g, x0, x1, cy, amp, n, i => ((i + 0.5) / n <= got ? (f ? cl01(f((i + 0.5) / n, i)) : lvl(i + sc, 3)) : 0.012), { c1: TOK.ink, c0: TOK.soft, u: playing ? head : got, fat: tiny ? 0.56 : 0.46 });
      if (playing) {   // the playhead: a slate line across the trace
        const hx = x0 + (x1 - x0) * head; g.save(); g.strokeStyle = TOK.slate; g.lineCap = 'round'; g.lineWidth = Math.max(lw * 1.6, tiny ? 16 : 8);
        seg(g, hx, c.y + 14, hx, c.y + c.h - 14); g.restore(); A.head = { x: hx, y: cy };
      }
    }
    const by = 190, bh = 228, pd = o.press === 'del' || o.press === 'delete', ps = o.press === 'send';
    const btn = (bx, fill, name) => { rr(g, bx, by, 196, bh, 30); g.fillStyle = fill; g.fill(); if (!tiny) { g.strokeStyle = TOK.ink; g.lineWidth = lw; g.stroke(); } A[name] = R4(bx, by, 196, bh); };
    btn(-206, pd ? TOK.soft : TOK.rule, 'del'); btn(10, ps ? TOK.slate : TOK.slatePale, 'send');
    A.bin = { x: -108, y: by + 80, r: 44 };
    if (!tiny) {
      binIcon(g, -108, by + 80, 88, pd ? TOK.paper : TOK.ink, Math.max(lw * 1.5, 5), pd || st === 'deleted' ? 1 : 0);
      arrowIcon(g, 108, by + 80, 88, ps ? TOK.paper : TOK.ink, Math.max(lw * 1.5, 5));
      word(g, px, 'DELETE', -108, by + 194, 43, { w: 900, a: 'center', c: pd ? TOK.paper : TOK.ink, max: 170, sp: 1.5 });
      word(g, px, 'SEND', 108, by + 194, 43, { w: 900, a: 'center', c: ps ? TOK.paper : TOK.ink, max: 170, sp: 2.5 });
    }
  }
  function scrMessage(g, o, px, lw, d12, A) {
    const tiny = px < 0.16, hy = SY + 72;
    g.fillStyle = TOK.cream; g.fillRect(SX, SY, SW, 110); g.strokeStyle = TOK.rule; g.lineWidth = lw; seg(g, SX, SY + 110, SX + SW, SY + 110);
    let hx = -200;
    if (!tiny) {   // one string in two weights: ELLIE • little sister
      const parts = [['ELLIE', 900], [' • ', 400], ['little sister', 400]];
      const meas = sz => parts.reduce((a, q) => { g.font = fontOf(sz, q[1]); return a + g.measureText(q[0]).width; }, 0);
      let size = 39, tot = meas(size); if (tot > 366) { size *= 366 / tot; tot = 366; }
      g.fillStyle = TOK.ink; g.textAlign = 'left'; g.textBaseline = 'alphabetic';
      if (size * px < READ_PX) g.fillRect(hx, hy - size * 0.5, tot, size * 0.34);
      else for (const q of parts) { g.font = fontOf(size, q[1]); g.fillText(q[0], hx, hy); hx += g.measureText(q[0]).width; }
      hx = -200 + tot;
    } else { g.fillStyle = TOK.ink; g.fillRect(-200, hy - 30, 230, 26); hx = 40; }
    const dp = { x: tiny ? 140 : hx + 26, y: hy - (tiny ? 17 : 13), r: tiny ? 36 : 13 }, dv = o.dot === true ? 1 : cl01(o.dot);
    if (dv > 0 && !(o.dotBlink && o.t != null && d12 % 12 >= 8)) { g.beginPath(); g.arc(dp.x, dp.y, dp.r * dv, 0, TAU); g.fillStyle = TOK.rec; g.fill(); }
    A.dot = dp;
    let yy = SY + 110 + 26;
    if (o.text !== false) {
      const str = 'Still awake? Can you send the boat song?', size = 42, lines = tiny ? [] : wrapLines(g, str, fontOf(size, 700), 344);
      g.font = fontOf(size, 700);
      const bw = tiny ? 300 : Math.max.apply(null, lines.map(l => g.measureText(l).width)) + 56, bh = tiny ? 150 : lines.length * 52 + 42;
      g.beginPath(); g.roundRect(-206, yy, bw, bh, [30, 30, 30, 8]); g.fillStyle = TOK.rule; g.fill();
      lines.forEach((l, i) => word(g, px, l, -178, yy + 60 + i * 52, size, { w: 700 }));
      A.text = R4(-206, yy, bw, bh); yy += bh + 20;
    }
    if (o.voice !== false) {
      const bw = 392, bh = 124, bx = -206, cyb = yy + bh / 2, vt = typeof o.voiceTrace === 'function' ? o.voiceTrace : null;
      g.beginPath(); g.roundRect(bx, yy, bw, bh, [30, 30, 30, 8]); g.fillStyle = TOK.rule; g.fill();
      if (!tiny) {
        g.beginPath(); g.arc(bx + 62, cyb, 36, 0, TAU); g.fillStyle = TOK.ink; g.fill(); g.fillStyle = TOK.paper;
        if (o.playing) { g.fillRect(bx + 48, cyb - 15, 10, 30); g.fillRect(bx + 66, cyb - 15, 10, 30); }
        else { g.beginPath(); g.moveTo(bx + 52, cyb - 17); g.lineTo(bx + 80, cyb); g.lineTo(bx + 52, cyb + 17); g.closePath(); g.fill(); }
        bars(g, bx + 116, bx + bw - 26, cyb, 34, 16, i => vt ? cl01(vt((i + 0.5) / 16, i)) : lvl(i, 11), { u: cl01(o.u), c1: TOK.ink, c0: TOK.soft, fat: 0.42 });
      } else bars(g, bx + 30, bx + bw - 30, cyb, 40, 6, i => vt ? cl01(vt((i + 0.5) / 6, i)) : lvl(i, 11), { c1: TOK.ink, fat: 0.5 });
      A.bubble = R4(bx, yy, bw, bh); A.play = { x: bx + 62, y: cyb, r: 36 }; yy += bh + 14;
      const tr = o.transcript === true ? 1 : cl01(o.transcript);
      if (tr > 0 && !tiny) {   // the line under the voice message, a word at a time
        const str = 'How does it end again?', wds = str.split(' '); g.font = fontOf(40, 400, true);
        const full = g.measureText(str).width, size = full > 404 ? 40 * 404 / full : 40;
        word(g, px, wds.slice(0, Math.max(1, Math.round(tr * wds.length))).join(' '), -200, yy + 40, size, { w: 400, i: true });
        A.transcript = R4(-200, yy + 4, Math.min(full, 404), 48); yy += 62;
      }
    }
    const reply = o.reply || 'none';
    if (reply !== 'none') {
      const bw = 270, bh = 124, bx = 206 - bw, ry = Math.max(yy + 12, 150);
      g.beginPath(); g.roundRect(bx, ry, bw, bh, [30, 30, 8, 30]);
      if (reply === 'empty') { g.save(); g.setLineDash([16, 15]); g.strokeStyle = TOK.slate; g.lineWidth = Math.max(lw, 3.5); g.stroke(); g.restore(); }
      else { g.fillStyle = TOK.slatePale; g.fill(); bars(g, bx + 30, bx + bw - 30, ry + bh / 2, 34, tiny ? 5 : 12, i => lvl(i, 23), { c1: TOK.ink, fat: 0.42 }); }
      A.reply = R4(bx, ry, bw, bh);
    }
    const cy0 = 344, ch = 104, comp = o.compose || 'idle', ps = o.press === 'send';
    g.strokeStyle = TOK.rule; g.lineWidth = lw; seg(g, SX, cy0 - 20, SX + SW, cy0 - 20);
    rr(g, -206, cy0, 240, ch, 52); g.fillStyle = TOK.paper; g.fill(); g.strokeStyle = TOK.rule; g.lineWidth = Math.max(lw, 3.5); g.stroke();
    const rd = { x: -154, y: cy0 + ch / 2, r: 20 };
    g.beginPath(); g.arc(rd.x, rd.y, rd.r, 0, TAU);
    if (comp === 'recording' && !(o.t != null && d12 % 12 >= 8)) { g.fillStyle = TOK.rec; g.fill(); } else { g.strokeStyle = comp === 'idle' ? TOK.soft : TOK.rec; g.lineWidth = Math.max(lw, 4); g.stroke(); }
    if (comp !== 'idle') bars(g, -120, 14, rd.y, 26, 9, i => lvl(i + (comp === 'recording' && o.t != null ? Math.floor(d12 / 2) : 0), 5), { c1: TOK.ink, fat: 0.42 });
    A.recDot = rd;
    rr(g, 50, cy0, 156, ch, 30); g.fillStyle = ps ? TOK.slate : TOK.slatePale; g.fill(); if (!tiny) { g.strokeStyle = TOK.ink; g.lineWidth = lw; g.stroke(); word(g, px, 'SEND', 128, cy0 + ch / 2 + 15, 42, { w: 900, a: 'center', c: ps ? TOK.paper : TOK.ink, max: 126, sp: 2 }); }
    A.send = R4(50, cy0, 156, ch);
  }
  function scrDraft(g, o, px, lw, d12, A) {
    const tiny = px < 0.16, close = cl01(o.close), nL = Math.max(1, o.lines || 4), typed = (o.typed == null ? 1 : cl01(o.typed)) * (1 - smooth(close / 0.6));
    const open = 1 - smooth((close - 0.6) / 0.4), bar = (x, y, w, c) => { g.fillStyle = c; rr(g, x, y - 7, w, 14, 7); g.fill(); };
    g.fillStyle = TOK.cream; g.fillRect(SX, SY, SW, 110); g.strokeStyle = TOK.rule; g.lineWidth = lw; seg(g, SX, SY + 110, SX + SW, SY + 110);
    bar(-200, SY + 58, 210, TOK.soft);
    g.beginPath(); g.roundRect(-206, -340, 310, 128, [30, 30, 30, 8]); g.fillStyle = TOK.rule; g.fill(); bar(-178, -296, 240, TOK.soft); bar(-178, -256, 170, TOK.soft);
    g.beginPath(); g.roundRect(-40, -186, 246, 88, [30, 30, 8, 30]); g.fillStyle = TOK.slatePale; g.fill(); bar(-12, -142, 180, TOK.ink);
    // the draft: ruled lines in the field, the caret after the last of them, beside SEND
    const lineH = 48, fh = lerp(104, 56 + nL * lineH, open), fy = 448 - fh, ps = o.press === 'send';
    g.strokeStyle = TOK.rule; g.lineWidth = lw; seg(g, SX, fy - 20, SX + SW, fy - 20);
    rr(g, -206, fy, 240, fh, 34); g.fillStyle = TOK.paper; g.fill(); g.strokeStyle = TOK.rule; g.lineWidth = Math.max(lw, 3.5); g.stroke();
    const wds = [1, 0.9, 1, 0.84, 0.95, 0.7], LWd = 186, tot = Array.from({ length: nL }, (_, i) => wds[i % 6] * LWd), sum = tot.reduce((a, b) => a + b, 0);
    let left = typed * sum, cx = -180, cyc = fy + 28 + 24;
    for (let i = 0; i < nL && open > 0.02; i++) {
      const ly = fy + 28 + i * lineH * open + 24, w = Math.min(tot[i], left);
      if (w > 1) bar(-180, ly, w, TOK.ink);
      if (left >= 0) { cx = -180 + Math.max(0, w) + 10; cyc = ly; }
      left -= tot[i]; if (left < 0) break;
    }
    const caretOn = o.cursor != null ? !!o.cursor : (close < 1 && (o.t == null || d12 % 12 < 6));
    if (caretOn && !tiny) { g.fillStyle = TOK.ink; g.fillRect(cx, cyc - 20, 6, 40); }
    A.cursor = { x: cx + 3, y: cyc }; A.field = R4(-206, fy, 240, fh);
    rr(g, 50, 344, 156, 104, 30); g.fillStyle = ps ? TOK.slate : TOK.slatePale; g.fill(); if (!tiny) { g.strokeStyle = TOK.ink; g.lineWidth = lw; g.stroke(); word(g, px, 'SEND', 128, 344 + 67, 42, { w: 900, a: 'center', c: ps ? TOK.paper : TOK.ink, max: 126, sp: 2 }); }
    A.send = R4(50, 344, 156, 104);
  }
  const SCREENS = { recorder: scrRecorder, message: scrMessage, draft: scrDraft };
  function phone(g, x, y, s, o) {
    o = o || {}; s = s || 1; const k = s / 10, rot = o.rot || 0, d12 = D2(o.t), name = o.screen || 'recorder';
    if (name !== 'off' && !SCREENS[name]) throw new Error('POPW.ep02.phone: screen is recorder | message | draft | off');
    g.save(); g.translate(x, y); if (rot) g.rotate(rot); g.scale(k, k); g.lineCap = 'round'; g.lineJoin = 'round';
    const px = devScale(g), lw = Math.max((o.lw != null ? o.lw : K.LW) / k * Math.min(1, 0.45 + s / 12), 1.1 / px), A = {};
    rr(g, -PH.w / 2, -PH.h / 2, PH.w, PH.h, PH.r); g.fillStyle = col(o.body, 'ink'); g.fill(); g.strokeStyle = col(o.ink, 'ink'); g.lineWidth = lw; g.stroke();
    if (px >= 0.16) { rr(g, -PH.w / 2 + 8, -PH.h / 2 + 8, PH.w - 16, PH.h - 16, PH.r - 8); g.strokeStyle = col(o.rim, 'soft'); g.lineWidth = Math.max(lw * 0.6, 1 / px); g.stroke(); }
    g.save(); rr(g, SX, SY, SW, SH2, 40); g.fillStyle = name === 'off' ? TOK.nightDeep : col(o.paper, 'paper'); g.fill(); g.clip();
    if (name !== 'off') SCREENS[name](g, o, px, lw, d12, A);
    g.restore(); g.restore();
    const m = new DOMMatrix().translate(x, y).rotate(rot / DEG).scale(k, k);
    const out = mapA(A, p => { const q = m.transformPoint(new DOMPoint(p.x, p.y)); const r = { x: q.x, y: q.y }; if (p.w != null) { r.w = p.w * k; r.h = p.h * k; r.rot = rot; } if (p.r != null) r.r = p.r * k; return r; });
    const P = (lx, ly) => { const q = m.transformPoint(new DOMPoint(lx, ly)); return { x: q.x, y: q.y }; };
    return Object.assign(out, { centre: { x, y }, body: { x, y, w: PH.w * k, h: PH.h * k, rot }, screen: Object.assign(P(0, 0), { w: SW * k, h: SH2 * k, rot }),
      top: P(0, -PH.h / 2), bottom: P(0, PH.h / 2), left: P(-PH.w / 2, 0), right: P(PH.w / 2, 0), corners: [P(-250, -500), P(250, -500), P(250, 500), P(-250, 500)], s, rot });
  }
  // a small desk stand; origin = its foot's centre on a surface. s 1 holds a phone of s 1. layer: 'back' | 'front' | 'all'
  function phoneStand(g, x, y, s, o) {
    o = o || {}; s = s || 1; const layer = o.layer || 'all', lean = o.lean || 0, ps = o.phone == null ? s : o.phone;
    g.save(); g.translate(x, y); g.scale(s, s); g.lineJoin = 'round'; g.lineWidth = Math.min(o.lw != null ? o.lw : K.LW, 0.9 + 1.2 * s) / s; g.strokeStyle = col(o.ink, 'ink');
    if (layer !== 'front') {
      g.beginPath(); g.roundRect(-8, -64, 16, 60, 4); g.fillStyle = col(o.shade, 'soft'); g.fill(); g.stroke();
      g.beginPath(); g.roundRect(-31, -7, 62, 7, [3.5, 3.5, 1, 1]); g.fillStyle = col(o.colour, 'slate'); g.fill(); g.stroke();
    }
    if (layer !== 'back') { g.beginPath(); g.roundRect(-24, -17, 48, 11, 4); g.fillStyle = col(o.colour, 'slate'); g.fill(); g.stroke(); }
    g.restore();
    const seat = { x, y: y - 12 * s }, at = q => ({ x: seat.x + Math.sin(lean) * 50 * q, y: seat.y - Math.cos(lean) * 50 * q });
    return { base: { x, y }, seat, phone: at(ps), phoneAt: at, rot: lean, top: { x, y: y - 64 * s }, s };
  }
  // the record light: a flat disc in `rec`. on 0-1 (it pops on), blink (with t: on 8 drawings in 12), ring 0-1 (one flat ring opening; no glow)
  function recLight(g, x, y, r, o) {
    o = o || {}; r = r || 20; const on = o.on == null || o.on === true ? 1 : o.on === false ? 0 : cl01(o.on), dark = o.blink && o.t != null && D2(o.t) % 12 >= 8;
    g.save();
    if (o.socket) { g.beginPath(); g.arc(x, y, r * 1.3, 0, TAU); g.fillStyle = col(o.socket === true ? 'ink' : o.socket, 'ink'); g.fill(); }
    if (o.ring != null && o.ring > 0 && o.ring < 1) { const q = cl01(o.ring); g.beginPath(); g.arc(x, y, r * (1.25 + 1.1 * q), 0, TAU); g.strokeStyle = TOK.rec; g.lineWidth = Math.max(0.5, r * 0.2 * (1 - q)); g.stroke(); }
    g.beginPath(); g.arc(x, y, r * (on > 0 && !dark ? 0.55 + 0.45 * on : 1), 0, TAU);
    if (on > 0 && !dark) { g.fillStyle = TOK.rec; g.fill(); } else if (o.off !== false) { g.strokeStyle = col(o.offColour, 'soft'); g.lineWidth = Math.max(1.5, r * 0.14); g.stroke(); }
    g.restore();
    return { x, y, r, on: on > 0 && !dark };
  }

  // ================================================================== THE PAPER WAVEFORM
  // A strip of paper (150 units high) with one ink line. World X runs along the paper; features sit at fixed X.
  const WPAT = { bus: 560, fan: 980, flat: [1250, 1560], len: 1900, h: 150 };
  const gauss = (X, c, w) => Math.exp(-((X - c) * (X - c)) / (2 * w * w));
  function wpLevel(X, at, fanU) {   // 0-1: the line's height above its base at X
    const fl = at.flat, m = X <= fl[0] - 36 ? 1 : X >= fl[1] + 36 ? 1 : X >= fl[0] && X <= fl[1] ? 0 : X < fl[0] ? (fl[0] - X) / 36 : (X - fl[1]) / 36;
    const rip = 0.03 * Math.sin(X * 0.17) + 0.03 * Math.sin(X * 0.083 + 1) + 0.01 * Math.sin(X * 0.41 + 2);
    const hills = 0.72 * gauss(X, at.bus, 86) + 0.8 * (1 - (fanU || 0)) * gauss(X, at.fan, 40) + 0.26 * gauss(X, at.bus - 330, 46) + 0.2 * gauss(X, at.fan + 150, 30) + 0.34 * gauss(X, fl[1] + 190, 52) + 0.16 * gauss(X, at.bus + 215, 34);
    return Math.max(0, (0.07 + rip + hills)) * smooth(m);
  }
  function wavePaper(g, x, y, s, o) {
    o = o || {}; s = s || 1;
    const at = Object.assign({}, WPAT, o.at || {}), W = o.w == null ? at.len : o.w, sc = o.scroll || 0, H = at.h, rot = o.rot || 0, d12 = D2(o.t), fanU = cl01(o.fan);
    const base = H * 0.27, amp = H * 0.6, Y = X => base - amp * wpLevel(X, at, fanU), drawn = o.drawn == null ? 1 : cl01(o.drawn);
    const m = new DOMMatrix().translate(x, y).rotate(rot / DEG).scale(s, s), P = (lx, ly) => { const q = m.transformPoint(new DOMPoint(lx, ly)); return { x: q.x, y: q.y }; };
    g.save(); g.translate(x, y); if (rot) g.rotate(rot); g.scale(s, s); g.lineCap = 'round'; g.lineJoin = 'round';
    const lw = (o.lw != null ? o.lw : K.LW) / s, ink = col(o.ink, 'ink');
    g.beginPath(); g.rect(0, -H / 2, W, H); g.fillStyle = col(o.colour, 'paper'); g.fill(); g.strokeStyle = ink; g.lineWidth = lw; g.stroke();
    g.save(); g.beginPath(); g.rect(0, -H / 2, W, H); g.clip();
    g.fillStyle = TOK.rule; for (let X = Math.ceil(sc / 40) * 40; X < sc + W; X += 40) g.fillRect(X - sc - 1.5, H / 2 - 16, 3, X % 200 === 0 ? 16 : 9);   // ruled ticks along the lower edge
    // the line
    const X1 = sc + W * drawn; g.beginPath();
    for (let X = sc; X <= X1 + 0.01; X += 3) { const yy = Y(X); if (X === sc) g.moveTo(0, yy); else g.lineTo(X - sc, yy); }
    g.strokeStyle = col(o.trace, 'ink'); g.lineWidth = Math.max(lw, (o.traceW || 4.2)); g.stroke();
    const A = {};
    // the fan where the second peak was: a small desk fan seen from the front (guard ring, three blades), turning with a wobble
    if (fanU > 0 && at.fan >= sc - 80 && at.fan <= sc + W + 80) {
      const R = 42 * smooth(fanU), cx = at.fan - sc + (o.t != null ? [0, 1.6, 0, -1.6][d12 % 4] : 0), by = Y(at.fan), cy = by - R - 10, a0 = (o.t != null ? d12 * 0.42 : 0.3) + (o.fanA || 0);
      g.strokeStyle = TOK.ink; g.lineWidth = Math.max(lw, 3.6); seg(g, cx, by - 10, cx, by); seg(g, cx - R * 0.5, by, cx + R * 0.5, by);
      g.save(); g.translate(cx, cy); g.rotate(o.t != null ? [0.06, 0, -0.06, 0][d12 % 4] : 0);
      g.beginPath(); g.arc(0, 0, R, 0, TAU); g.fillStyle = col(o.colour, 'paper'); g.fill(); g.stroke();
      for (let i = 0; i < 3; i++) { const a = a0 + i * TAU / 3, r = R * 0.8; g.save(); g.rotate(a); g.beginPath(); g.moveTo(r * 0.12, 0); g.bezierCurveTo(r * 0.3, -r * 0.42, r * 0.92, -r * 0.36, r, -r * 0.04); g.bezierCurveTo(r * 0.9, r * 0.16, r * 0.4, r * 0.12, r * 0.12, 0); g.closePath(); g.fillStyle = TOK.ink; g.fill(); g.restore(); }
      g.beginPath(); g.arc(0, 0, R * 0.15, 0, TAU); g.fillStyle = col(o.colour, 'paper'); g.fill(); g.lineWidth = Math.max(lw, 2.6); g.stroke();
      g.restore(); A.fan = Object.assign(P(cx, cy), { r: R * s });
    } else A.fan = Object.assign(P(at.fan - sc, Y(at.fan)), { r: 0 });
    // the bus: a tiny ink bus riding the line over the first peak
    if (o.bus != null) {
      const bu = cl01(o.bus), Xb = at.bus - 190 + 380 * bu, yb = Y(Xb), sl = Math.atan2(Y(Xb + 12) - Y(Xb - 12), 24), k = o.busS || 1;
      g.save(); g.translate(Xb - sc, yb - 2.5); g.rotate(sl); g.scale(k, k);
      g.fillStyle = TOK.ink; g.beginPath(); g.roundRect(-23, -25, 46, 20, [5, 7, 2, 2]); g.fill();
      g.fillStyle = TOK.paper; for (let i = 0; i < 4; i++) g.fillRect(-19 + i * 9.6, -21, 6.6, 7); g.fillRect(-23, -10.5, 46, 1.6);
      g.fillStyle = TOK.ink; for (const wx of [-13, 13]) { g.beginPath(); g.arc(wx, -4.2, 5.2, 0, TAU); g.fill(); }
      g.fillStyle = TOK.paper; for (const wx of [-13, 13]) { g.beginPath(); g.arc(wx, -4.2, 1.8, 0, TAU); g.fill(); }
      g.restore(); A.bus = Object.assign(P(Xb - sc, yb - 14), { rot: sl + rot });
    }
    g.restore(); g.restore();
    const f0 = at.flat[0] - sc, f1 = at.flat[1] - sc;
    return Object.assign(A, {
      left: P(0, 0), right: P(W, 0), rect: Object.assign(P(W / 2, 0), { w: W * s, h: H * s, rot }),
      flat: Object.assign(P((f0 + f1) / 2, base - 24), { w: (f1 - f0) * s, h: 64 * s, rot, a: P(f0, base), b: P(f1, base) }),
      peak: P(at.bus - sc, Y(at.bus)), pen: P(W * drawn, Y(X1)), at: X => P(X - sc, Y(X)), h: H * s, s, rot,
    });
  }
  wavePaper.AT = WPAT;
  wavePaper.level = (X, fanU) => wpLevel(X, WPAT, fanU);

  // ================================================================== THE TAPE
  // A spool unwinding along the page's path (points in page px, smoothed). u 0-1 = how much of the path has tape on it.
  function tape(g, o) {
    o = o || {}; const pts = (o.path || []).map(pt); if (pts.length < 2) throw new Error('POPW.ep02.tape: path needs two points or more');
    const P = [], n = pts.length;
    for (let i = 0; i < n - 1; i++) { const a = pts[Math.max(0, i - 1)], b = pts[i], c = pts[i + 1], d = pts[Math.min(n - 1, i + 2)]; for (let k = 0; k < 18; k++) { const t = k / 18, t2 = t * t, t3 = t2 * t, f = (p0, p1, p2, p3) => 0.5 * (2 * p1 + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3); P.push({ x: f(a.x, b.x, c.x, d.x), y: f(a.y, b.y, c.y, d.y) }); } }
    P.push(pts[n - 1]);
    const L = [0]; for (let i = 1; i < P.length; i++) L.push(L[i - 1] + Math.hypot(P[i].x - P[i - 1].x, P[i].y - P[i - 1].y));
    const tot = L[L.length - 1], u = o.u == null ? 1 : cl01(o.u);
    const at = q => { const d = cl01(q) * tot; let i = 1; while (i < P.length - 1 && L[i] < d) i++; const f = (d - L[i - 1]) / Math.max(1e-6, L[i] - L[i - 1]); return { x: lerp(P[i - 1].x, P[i].x, f), y: lerp(P[i - 1].y, P[i].y, f), ang: Math.atan2(P[i].y - P[i - 1].y, P[i].x - P[i - 1].x), i }; };
    const w = o.w || 18, lw = o.lw != null ? o.lw : K.LW, c = col(o.colour, 'soft'), ink = col(o.ink, 'ink'), r1 = o.r || 78, side = (o.side || 1) < 0 ? -1 : 1;
    const wound = lerp(r1 * 0.88, r1 * 0.36, u * (o.empties == null ? 1 : cl01(o.empties))), a0 = at(0), nx = -Math.sin(a0.ang) * side, ny = Math.cos(a0.ang) * side;
    const sp = o.spool ? pt(o.spool) : { x: P[0].x + nx * wound, y: P[0].y + ny * wound }, head = at(u);
    g.save(); g.lineCap = 'butt'; g.lineJoin = 'round';
    // the reel's flange, then the tape wound on it
    if (o.spool !== false) {
      g.beginPath(); g.arc(sp.x, sp.y, r1, 0, TAU); g.fillStyle = col(o.reel, 'cream'); g.fill(); g.strokeStyle = ink; g.lineWidth = lw; g.stroke();
      g.beginPath(); g.arc(sp.x, sp.y, wound, 0, TAU); g.fillStyle = c; g.fill(); g.stroke();
    }
    if (u > 0) {
      const path = () => { g.beginPath(); g.moveTo(o.spool ? sp.x + (P[0].x - sp.x) : P[0].x, P[0].y); for (let i = 1; i <= head.i - 1; i++) g.lineTo(P[i].x, P[i].y); g.lineTo(head.x, head.y); };
      path(); g.strokeStyle = ink; g.lineWidth = w + 2 * lw; g.stroke(); path(); g.strokeStyle = c; g.lineWidth = w; g.stroke();
      g.save(); g.translate(head.x, head.y); g.rotate(head.ang); g.strokeStyle = ink; g.lineWidth = lw; g.lineCap = 'round'; seg(g, 0, -w / 2, 0, w / 2); g.restore();   // the cut end
    }
    if (o.spool !== false) {
      const a = (o.a || 0) - side * (u * tot) / (r1 * 0.62);
      g.beginPath(); g.arc(sp.x, sp.y, r1 * 0.27, 0, TAU); g.fillStyle = ink; g.fill();
      g.fillStyle = col(o.reel, 'cream'); for (let i = 0; i < 3; i++) { g.beginPath(); g.arc(sp.x + Math.cos(a + i * TAU / 3) * r1 * 0.15, sp.y + Math.sin(a + i * TAU / 3) * r1 * 0.15, r1 * 0.052, 0, TAU); g.fill(); }
    }
    g.restore();
    return { head: { x: head.x, y: head.y, ang: head.ang }, spool: { x: sp.x, y: sp.y, r: r1, wound }, start: { x: P[0].x, y: P[0].y }, length: tot, at: q => { const p = at(q); return { x: p.x, y: p.y, ang: p.ang }; } };
  }

  // ================================================================== SIX NOTES AND AN EMPTY SEVENTH
  // Marks at the tune's heights on one plain line. Origin = the left end of the line; w = four beats across.
  function sixNotes(g, x, y, s, o) {
    o = o || {}; s = s || 1;
    const SG = (root.EP && root.EP.SONG) || {}, step = SG.step || [0, 1, 3, 4, 3, 1, 0], beat = SG.beat || 60 / 72;
    const on = (SG.at || [0, 0.5, 1, 2, 2.5, 3, 4].map(b => b * beat)).map(v => v / beat), dur = (SG.len || [0.5, 0.5, 1, 0.5, 0.5, 1, 3].map(b => b * beat)).map(v => v / beat);
    const W = o.w || 560, bw = W / 4, sh = o.stepH || 30, pad = o.pad == null ? 40 : o.pad, ph = o.markH || 20, u = o.u == null ? -1 : +o.u;
    const ink = col(o.ink, 'line'), dotC = col(o.dotColour, 'line'), stamp = cl01(o.stamp), seal = cl01(o.seal), cut = o.cut == null ? seal : cl01(o.cut);
    const mk = i => { const len = Math.max(ph, Math.min(dur[i], 1) * bw * 0.8); return { x0: on[i] * bw, len, cx: on[i] * bw + len / 2, y: -pad - step[i] * sh }; };
    const Mk = step.map((_, i) => mk(i));
    const m = new DOMMatrix().translate(x, y).scale(s, s), P = (lx, ly) => { const q = m.transformPoint(new DOMPoint(lx, ly)); return { x: q.x, y: q.y }; };
    g.save(); g.translate(x, y); g.scale(s, s); g.lineCap = 'round'; g.lineJoin = 'round';
    const lw = (o.lw != null ? o.lw : K.LW) / s, x1 = Mk[6].x0 + Mk[6].len + 26;
    g.strokeStyle = ink; g.lineWidth = lw; seg(g, -26, 0, x1, 0);
    for (let i = 0; i < 7; i++) seg(g, Mk[i].x0 + ph / 2, 0, Mk[i].x0 + ph / 2, -9);   // a tick under each start
    for (let i = 0; i < 6; i++) {
      const k = Mk[i], sung = u >= i - 0.02, app = o.show == null ? 1 : cl01(o.show * 6 - i);
      if (app <= 0) continue;
      g.save(); g.lineWidth = lw * 0.7; g.setLineDash([2, 7]); seg(g, k.x0 + ph / 2, -12, k.x0 + ph / 2, k.y + ph / 2 + 4); g.restore();
      rr(g, k.x0, k.y - ph / 2, k.len * app, ph, ph / 2); if (sung || o.fill) { g.fillStyle = ink; g.fill(); } else { g.fillStyle = col(o.hollow, 'forest'); g.fill(); } g.lineWidth = lw; g.stroke();
    }
    { const k = Mk[6]; g.save(); g.setLineDash([9, 9]); g.lineWidth = lw; rr(g, k.x0, k.y - ph / 2, k.len, ph, ph / 2); g.stroke(); g.restore(); }   // the seventh: an empty place
    if (cut > 0) { const cx = Mk[5].x0 + Mk[5].len + (Mk[6].x0 - Mk[5].x0 - Mk[5].len) / 2, top = -pad - 4 * sh - 30; g.lineWidth = lw * 1.6; seg(g, cx, 0, cx, lerp(0, top, cut)); }
    const me = Mk[5], sx = me.cx, sealY = me.y;
    if (seal > 0) { const k = 1 + 0.18 * (1 - seal); g.save(); g.translate(sx, sealY); g.scale(k, k); g.beginPath(); g.arc(0, 0, 33, 0, TAU); g.fillStyle = col(o.hollow, 'forest'); g.fill(); sealMark(g, 0, 0, 32, col(o.sealColour, 'ochre'), Math.max(lw, 2.4)); g.restore(); }
    // the travelling dot: it hops from mark to mark and on into the empty place
    let dot = null;
    if (u >= 0 && o.dot !== false) {
      const uu = Math.min(u, 6), i = Math.min(5, Math.floor(uu)), fr = uu - i, a = Mk[i], b = Mk[i + 1], e = smooth(fr);
      const dx = lerp(a.x0 + ph / 2, b.x0 + ph / 2, e), dy = lerp(a.y, b.y, e) - Math.sin(fr * Math.PI) * 16 - ph / 2 - 15;
      g.beginPath(); g.arc(dx, dy, o.dotR || 11, 0, TAU); g.fillStyle = dotC; g.fill(); dot = P(dx, dy);
    }
    // the machine's seal die, coming down on "me"
    let die = null;
    if (o.stamp != null) {
      const yd = lerp(-pad - 4 * sh - 150, sealY - 2, smooth(stamp)), r = 30;
      g.strokeStyle = TOK.ink; g.lineWidth = lw;
      g.fillStyle = TOK.ochreDeep; g.beginPath(); g.rect(sx - 5, yd - 260, 10, 236); g.fill(); g.stroke();
      g.beginPath(); g.roundRect(sx - r * 0.62, yd - 44, r * 1.24, 24, 5); g.fillStyle = TOK.ochre; g.fill(); g.stroke();
      g.beginPath(); g.roundRect(sx - r, yd - 22, r * 2, 16, [6, 6, 2, 2]); g.fillStyle = TOK.ochre; g.fill(); g.stroke();
      g.beginPath(); g.rect(sx - r * 0.9, yd - 6, r * 1.8, 6); g.fillStyle = TOK.ochreDeep; g.fill(); g.stroke();
      die = P(sx, yd);
    }
    g.restore();
    return { marks: Mk.slice(0, 6).map(k => P(k.cx, k.y)), slot: Object.assign(P(Mk[6].cx, Mk[6].y), { w: Mk[6].len * s, h: ph * s }), me: P(me.cx, me.y), dot, die,
      line: { a: P(-26, 0), b: P(x1, 0) }, top: P(W / 2, -pad - 4 * sh - ph), w: x1 * s, h: (pad + 4 * sh + ph) * s, s };
  }
  // where the dot is at `sec` seconds after "Lit" (it reaches the empty seventh place when "home" should start)
  sixNotes.uAt = function (sec) {
    const SG = (root.EP && root.EP.SONG) || {}, beat = SG.beat || 60 / 72, at = SG.at || [0, 0.5, 1, 2, 2.5, 3, 4].map(b => b * beat);
    if (sec <= 0) return 0; for (let i = 0; i < 6; i++) if (sec < at[i + 1]) return i + (sec - at[i]) / (at[i + 1] - at[i]); return 6;
  };

  K.add('prop', 'machine', machine);
  K.add('prop', 'ticket', ticket);
  K.add('graphic', 'ticketBars', ticketBars);
  K.add('prop', 'gear', gear);
  K.add('prop', 'phone', phone);
  K.add('prop', 'phoneStand', phoneStand);
  K.add('prop', 'recLight', recLight);
  K.add('graphic', 'wavePaper', wavePaper);
  K.add('graphic', 'tape', tape);
  K.add('graphic', 'sixNotes', sixNotes);
})(typeof window !== 'undefined' ? window : globalThis);
