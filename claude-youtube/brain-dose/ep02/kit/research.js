/*!
 * kit/research.js: Episode 02's three studies on cream (BDR's research look) and the props. Owner: Research and props.
 * Load after pop_world.js, pop_people.js, brain-dose/kit/bd_research.js and kit/ep02_kit.js; await BDR.fonts() before
 * drawing type. Everything is added through POPW.ep02.add (K = POPW.ep02 below); nothing in POPW or BDR is changed.
 * Sheets (each cell 480 px wide; page.html?cell=N draws one cell at 1920 x 1080): kit/sheets/research/study_d.html,
 * study_b1.html, study_b2.html, study_a.html, props.html (props.html?all=1 also loads the other kit files).
 *
 * CONVENTIONS
 *   Builders  K.name(g, box, opts) -> anchors in page px. box = {x, y, w, h}, null = the 1920 x 1080 frame; a board is
 *             designed at 1920 x 1080 and scaled into its box (a box under 1625 px wide puts the source card under 22 px).
 *             opts.t = seconds since the board began; t omitted = the finished build, without drift.
 *             opts.cues = {step: seconds} over K.name.CUES (the defaults below; K.name.BUILD says the order in words).
 *             A cue set to null switches its step off. Drawings are on 2s: a step shows from floor(t * 12); things pop
 *             over 2 drawings. Nothing reads a clock or a random number: the same t draws the same frame.
 *   Drift     a board never sits frozen: a stepped zoom of up to 3% about its middle between two of its cues; the
 *             source card stays put. opts.drift: false | a number (the zoom itself) | {t0, t1, max}.
 *   Common    opts.bg (a colour; false = paint no ground), opts.ink, opts.lw, opts.source: false (no source card),
 *             opts.sourcePulse (a scale for a beat on the card), opts.cardScale (the card's size, default 1 = 26 px type).
 *   Props     K.name(g, x, y, s, opts) -> anchors in page px. opts.rot (rad), opts.lw (page px, default 2.75),
 *             opts.ink. Rects are {x, y, w, h} from the top-left corner; points are {x, y}.
 *   Words     K.researchText() returns every string this file can write (frozen; STORY.md's, character for
 *             character). Lato in BDR's roles, Marcellus for the spines and the envelope; all of it joins
 *             BDR.setEdge and BDR.textLog. Nothing is under 22 px at s = 1 or in a full-frame box.
 *   Numbers   on screen: 22; 80.52% 69.27% 52.98%; the ticks 0% 25% 50% 75% 100%; 113; the cards' years. No others.
 *   Colours   POPW.ep02.TOK only; no rec, no ochre. The source card's bar is forest (BDR.sourceCard is not used: it
 *             writes "[n] Authors (Year), Journal" with an ochre bar; this file's card has BDR's measures).
 *             Every colour option (ink, bg, fill, bar, colour, paper, wall ...) takes a token's NAME ('plum') or its
 *             value (TOK.plum) and throws on anything else (POPW.ep02.col).
 *   Caption   nothing that must be read sits in x 480-1440, y 960-1026 on any full-frame board.
 *
 * SOURCE CARDS (the boards draw their own; call this only for a card on its own)
 *   K.sourceCard(g, which 'A' | 'B' | 'D', x 96, y 54, {t, scale 1, reveal, pulse, mark, bar, fill, ink})
 *       -> {x, y, w, h, shown, text}. 62 px high, Lato 700 / 400 at 26 px; wipes in over 2 drawings, whole words only.
 *       reveal = [seconds, one per unit of K.sourceCard.UNITS[which]]: a unit waits for its time and gets a reading
 *       mark when it lands (mark: false = none).
 *
 * STUDY D (Brooks 2014, Study 1; rows 27-29)
 *   K.karaoke(g, x, y, s, {t, screen 'idle' | 'off' | 'score'})   the invented console; origin = the middle of its base
 *       -> {base, top, screen (rect), mic {x, y, r}, hook, body, left, right, footprint}. 336 x 384 at s 1; the
 *       microphone hangs on a hook at its right (to x +224). 'idle' ticks step with t; 'score' = the three bars, small.
 *   K.studyD(g, box, {t, cues, from, open, title, note, marks, beats, barColour, edge})   the score display, then the question
 *       cues  open 0, source 0.5, axis 1.0, title 1.5, excited 6.0, anxious 8.25, none 10.5, note 12.0, highest 15.0,
 *             close 22.0, question 22.5, scale 23.0, finding 25.5 (and labels: one time for all three bar labels, or
 *             {excited, anxious, none: seconds}: each bar's label at its own time, before its bar rises (row 28b))
 *       from  = the console's screen rect: the display opens out of it over 4 drawings from cue open (open 0-1 drives
 *             that by hand; while it opens the result is {open, panel}). title: false = no MEAN ACCURACY tag.
 *             note: false = no small line. beats {excited | none | anxious: [seconds]} = a pop on that value.
 *             marks: true = the three groups' mean ratings as dots on the scale (off by default; no numbers).
 *       The bars stand left to right EXCITED, NO STATEMENT, ANXIOUS and build in the narration's order (excited,
 *       anxious, none); each top is its number on the 0-100% axis; a value lands whole when its bar has stopped.
 *       After close + 4 drawings: How anxious did you feel? (84 px), seven empty circles, then the finding on a plate.
 *       t omitted = the last state (the question and the finding); for the finished chart pass cues {close: null}.
 *       -> {open, shut, panel, axis (rect), zero (y), bars [3: {key, value, rect, top, valueBox}], note, source,
 *           question, scale, finding}
 *   K.anxietyCard(g, x, y, s, {t, cues {card 0, question 0.25, scale 0.75, finding 3.0}, marks, card: false, scale: false})
 *       the question and the finding on a card of their own, centre (x, y); 1380 x 500 at s 1 (s >= 0.43 keeps the
 *       finding at 22 px). -> {card, question, scale, finding}
 *
 * STUDY B (Lovibond, Mitchell, Minard, Brady & Menzies 2009; rows 17-21)
 *   K.studyBSquare(g, box, {t, cues, colour 'burnt', dark, buttonColour, buttonShade, fingerColour})   row 17
 *       cues  light 0.25, means 2.2, button 4.5, ask 6.5, press 9.0, noShock 10.0
 *       a square lights; a line to a slot and the shock mark: it means a shock; the button; a hand hovers over it
 *       (HOLD); it presses (6 drawings); the mark goes dashed: no shock. dark: true = for a forest ground the page
 *       has painted (cream line, pale button and hand, no ground of its own).
 *       -> {square, slot, button {top, cap, base}, finger}
 *   K.studyBScreens(g, box, {t, cues, loose 1, colour 'burnt'})   row 18
 *       cues  in 0, turn 1.0, cable 2.4, back 5.0, same 6.5
 *       two identical screens turn round (6 drawings): one cable is in, one (screen `loose`, 0 | 1) lies loose and
 *       rocks; they turn back; both squares pop: from the seat they look the same.
 *       -> {desk (y), screens [2: {rect, centre, plug, back}], buttons [2: {top, base}], loose}
 *   K.studyB(g, box, {t, cues, target, fold, clear, targetR, shocks ['plum', 'burnt'], follow 'burnt', cardBig 1.3})   rows 19-21
 *       cues  source 0.17, names [0.4, 1.6, 2.8, 3.8, 4.9], year 7.0, journal 7.7, settle 8.6, squares 9.6, learn 11.2,
 *             follow 12.6, rows 13.6, stop 15.5, button 20.0, trials [20.8, 23.4, 25.0], noButton 22.8, remove 26.5,
 *             test 28.2, bubbleA 31.5, bubbleB 34.5, fold 38.5
 *       card B large and empty, five names landing on their words, year, journal, the card settling to its size;
 *       four squares (slate, moss, plum, burnt) and what each predicted; the burnt one followed into a top row and
 *       repeated in a lower row, a group of pictogram people by each; the shocks stop; the top row gets the button
 *       and a hand, the lower row a dashed place; each trial the square comes and goes in both rows and only the
 *       top row presses; the button is removed; the square is held; the top group's thought (square, then a shock),
 *       the lower group's (square, then nothing); the top square folds into `target`.
 *       target = the phone's delete button rect in page px: phone(...).del as Machine returns it (a CENTRE rect: it
 *       carries rot) or a top-left {x, y, w, h} (the fold runs 10 drawings from cue fold, or drive
 *       fold 0-1 yourself); targetR = its corner radius; clear 0-1 fades the rest of the board.
 *       -> {rows [2: {screen, square, slot, button {top, base}, finger, person, head, bubble}], learn [4 rects],
 *           fold (0-1), foldRect, source, square (the top row's square)}
 *   Pieces, for a page that needs one alone:
 *   K.labSquare(g, x, y, size, {colour slate | moss | plum | burnt, lit 1, k, rays 1 | 2, alpha, ghost}) -> rect (centre x, y)
 *   K.shockMark(g, x, y, s, {ghost, k, rot, alpha, weight}) -> rect   a small plain zigzag, 44 x 80 at s 1; ink, never red
 *   K.labButton(g, x, y, s, {press 0-1, ghost, alpha, colour, shade}) -> {top, cap, base, rest, w, h}   origin = middle of its base; 160 x 126
 *   K.labFinger(g, x, y, s, {rot, halo, alpha, colour}) -> {tip, wrist}   a pictogram hand, the fingertip at (x, y); 124 x 292, rot leans the cuff
 *   K.labScreen(g, x, y, w, h, {turn 0-1, cable 'in' | 'loose', wob, square, squareSize, lit, k, rays, standTo, bezel})
 *       -> {rect, centre, square, foot, back, plug, socket}   centre (x, y); turn 0.5 = edge-on, 1 = its back;
 *       bezel = the frame's colour, a token name (default ink; it is not a width)
 *   K.thoughtBubble(g, x, y, w, h, {to {x, y}, k, puffs 0-3, fill}) -> the room inside it (rect)
 *   K.foldSquare(g, from (rect), to (rect), u 0-1, {colour, back, r}) -> the rect now (u 1 = exactly `to`)
 *
 * STUDY A (Hackmann, Clark & McManus 2000; row 9). A link, not a cause: no arrow anywhere; `most` is only a word.
 *   K.studyA(g, box, {t, cues, every 2, pick 5, room: false})
 *       cues  source 0.17, year 0.5, names [1.6, 2.7, 3.6], journal 4.6, people 5.2, count 8.9, all 9.6, portrait 11.2,
 *             rooms [12.2, 13.1, 14.0], most 15.2, link 16.4, memory 17.0
 *       card A (the year lands first, as the narration says it); the 22 arrive one at a time in reading order, two
 *       rows of 11, one every `every` drawings; the numeral 22 lands when the last has (cues.people given without
 *       cues.count moves count with it); a small image card pops at each chest; card `pick` grows to the middle and
 *       is the pencilled self-portrait while the 22 draw down to a strip along the bottom; a plain room cuts in
 *       behind the card and changes twice (the card does not change by one line); the room goes, the card moves left
 *       with a pile behind it and the word most lands; a plain tie draws to a dashed memory frame.
 *       -> {people [rects of those who have arrived], count, card {rect, centre, right}, room, most, tie {a, b}, memory, source}
 *   K.outline(g, x, y, h, i 0-21, {k, alpha, fill}) -> {head {x, y, r}, top, chest, w, h, rect}   one of the 22; feet at (x, y)
 *   K.selfPortrait(g, x, y, s, {rot, deck 0-5, alpha, paper, pencil}) -> {rect, centre, left, right, top, bottom}   300 x 380, origin its centre
 *   K.imageCard(g, x, y, w, i, {k, alpha}) -> rect      K.plainRoom(g, rect, n 0 | 1 | 2) -> rect (moss hallway, plum table, night seats)
 *   K.tie(g, a, b, k 0-1)   a line with two round ends      K.memoryFrame(g, rect, {k}) -> rect
 *
 * BOOKS, THE ENVELOPE, ITS BOX (rows 8, 12)
 *   K.books(g, x, y, s, {n 2, u 1, lay 'flat' | 'stand', place 'beside' | 'on', slide 760})
 *       (x, y) = the left end of the first book ON its base line (the desk top: Sets' K.desk). Spines to us:
 *       SIGMUND FREUD • PSYCHOANALYSIS (plum), ALFRED ADLER • TELEOLOGY (slate), Marcellus 30 px at s 1 (s >= 0.74
 *       keeps 22 px). A spine is 92 thick and as long as its words. n: 1 = the first alone. u 0-1 = the second
 *       sliding in from the right (0 = not there, 1 = home). lay 'stand' = upright, the words reading down.
 *       -> {first, second (its home), secondNow, top, right}
 *   K.envelope(g, x, y, s, {rot, seal: false, figure 'lato' (default) | 'marcellus', alpha}) -> {rect, centre, top, bottom, words}
 *       sealed, marked TAKE 1 at 44 px; origin its centre; 320 x 200 at s 1. Marcellus draws the figure 1 like a
 *       capital I, so by default that one figure is set in Lato; figure: 'marcellus' gives the earlier all-Marcellus
 *       TAKE I. Keep it at s .55 or more in the frame (24 px type).
 *   K.latchBox(g, x, y, s, {open 0-1, latch 0-1, layer 'all' | 'back' | 'front', colour, inside, lid, metal})
 *       -> {rect, mouth, inside, latch, top, base}   origin = the middle of its base; 420 x 230 shut; night colours,
 *       a cream line. Draw 'back', then what falls in, then 'front'.
 *   K.takeDrop(g, x, y, s, {t, cues {drop 0, lid 0.9, latch 1.4}, from {x, y}, envScale 0.78, figure (as the envelope: Lato 1 by default), envelope: false})
 *       (x, y, s) = the box. The envelope waits at `from` (page px), falls (6 drawings) and goes down inside; the
 *       lid comes down (3 drawings); the latch swings shut (2 drawings, two ticks). -> {box, mouth, latch, envelope, shut, latched, landed}
 *
 * SMALL PROPS (rows 23-25)
 *   K.camera(g, x, y, s, {dir 1 | -1, look, colour, top, shutter, grip, rim, barrel, glass, rot, lw}) -> {rect, lens, button, grip, centre}
 *       a compact camera, front on; 240 x 152, origin its centre; the grip and the shutter are on the side away from
 *       dir. Colours (D1): a paper body, a slatePale top band, shutter and grip, a nightDeep lens barrel with ink
 *       glass in a rule rim, so it reads against Nora's slate cardigan, the plum kitchen and cameraHand's nightDeep
 *       sleeve. look: 'slate' = the earlier slate body; colour (the body), top, shutter, grip, rim, barrel, glass
 *       override one part each. Also K.camera(g, {x, y, w, h, dir}, opts): the object form (a rect and its dir; s =
 *       w / 240) takes the options as its second argument; Family's cameraHand takes it as is (camera: K.camera)
 *       and Nora's figure calls it with {lw, rot}.
 *   K.invitation(g, x, y, s, {rot, paper, trim}) -> {rect, centre, note}   the solo invitation: one note mark; 280 x 190
 *   K.choirPoster(g, x, y, s, {rot, paper}) -> {rect, centre, top}   ornament, note marks, ruled bars; no words; 320 x 440
 *   K.noteMark(g, x, y, h, {flag: false, ink})   one note; (x, y) = its head
 *   K.cake(g, x, y, s, {candles, variant 0 | 1 | 2, lit: false, t}) -> {rect, top, flames [points], candles, plate}
 *       origin = the middle of its base; 300 wide (the plate 372) at s 1; candles default 3, 4, 5 by variant; the
 *       flames are `line`. Also K.cake(g, {x, y, w, candles}): Family's family takes it as is (cake: K.cake).
 *   K.photoFrame(g, rect, {photo(g, inner), wall, floor, edge 0.05}) -> {rect, inner, photo, gap}
 *       the photograph for the back of a ticket: a white edge, a moss wall, the choir. photo draws the choir inside
 *       `inner` (Family's crowd); without it a plain choir with a gap in the second row. For the Machine's ticket:
 *       K.ticket(g, x, y, s, {flip: 1, photo: (g, r) => K.photoFrame(g, r, {photo: (g, q) => POPP.ep02.crowd(g, q)})}).
 */
(function (root) {
  'use strict';
  const POPW = root.POPW, BDR = root.BDR;
  if (!POPW || !POPW.ep02) throw new Error('research.js: load kit/ep02_kit.js first');
  if (!BDR || !BDR.sourceCard) throw new Error('research.js: load brain-dose/kit/bd_research.js first');
  const K = POPW.ep02, TOK = K.TOK, LW = K.LW, TAU = Math.PI * 2, DEG = Math.PI / 180, W = 1920, H = 1080;
  // every colour option: a token's name or value (POPW.ep02.col), else the default; anything else throws
  const C_ = (v, d) => K.col(v, d, 'research.js colour option');
  const FRAME = Object.freeze({ x: 0, y: 0, w: W, h: H });

  // ------------------------------------------------------------------ every string this file can write (STORY.md, exactly)
  const TEXT = Object.freeze({
    sourceA: 'Hackmann, Clark & McManus (2000) · Behaviour Research and Therapy',
    sourceB: 'Lovibond, Mitchell, Minard, Brady & Menzies (2009) · Behaviour Research and Therapy',
    sourceD: 'Brooks (2014) · Journal of Experimental Psychology: General · Study 1',
    count: '22', most: 'most',
    title: 'MEAN ACCURACY', ticks: Object.freeze(['0%', '25%', '50%', '75%', '100%']),
    bars: Object.freeze([Object.freeze({ key: 'excited', label: 'EXCITED', value: '80.52%' }), Object.freeze({ key: 'none', label: 'NO STATEMENT', value: '69.27%' }),
      Object.freeze({ key: 'anxious', label: 'ANXIOUS', value: '52.98%' })]),
    note: '113 students · one song · one study',
    question: 'How anxious did you feel?', finding: 'No clear difference in reported anxiety',
    freud: 'SIGMUND FREUD • PSYCHOANALYSIS', adler: 'ALFRED ADLER • TELEOLOGY', take: 'TAKE 1',
  });

  // ------------------------------------------------------------------ helpers (BDR's conventions: t in seconds, drawings on 2s)
  const D = t => Math.floor((t || 0) * 12 + 1e-6);
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const lerp = (a, b, u) => a + (b - a) * u;
  const ease = u => { u = clamp(u, 0, 1); return u * u * (3 - 2 * u); };
  const easeOut = u => { u = clamp(u, 0, 1); return 1 - (1 - u) * (1 - u); };
  // drawings since cue c (t null = the finished build; c null = that step is switched off)
  const since = (t, c) => c == null ? -1 : t == null ? 1e6 : D(t) - D(c);
  const at = (t, c) => since(t, c) >= 0;
  // a move that starts at cue c and takes n drawings: stepped, eased out (BDR.prog)
  const prog = (t, c, n) => { const k = since(t, c); if (k < 0) return 0; if (k >= n) return 1; const u = (k + 1) / (n + 1); return 1 - (1 - u) * (1 - u); };
  // a pop on arrival (2 drawings), or a beat on something already up
  const pop = (t, c, ks) => { const k = since(t, c); ks = ks || [1.12, 0.97]; return k >= 0 && k < ks.length ? ks[k] : 1; };
  const beat = (t, list, ks) => { let k = 1; for (const c of [].concat(list == null ? [] : list)) { const p = pop(t, c, ks || [1.14, 0.96]); if (p !== 1) k = p; } return k; };
  const hash = (a, b) => { let h = Math.imul((a | 0) ^ 0x45d9f3b, 0x27d4eb2d) ^ Math.imul((b | 0) + 0x165667b1, 0x85ebca6b); h ^= h >>> 15; h = Math.imul(h, 0x2c1b3c6d); h ^= h >>> 12; return ((h >>> 0) % 100000) / 100000; };
  const rr = (g, x, y, w, h, r) => { g.beginPath(); g.roundRect(x, y, w, h, r); };
  const seg = (g, x0, y0, x1, y1) => { g.beginPath(); g.moveTo(x0, y0); g.lineTo(x1, y1); g.stroke(); };
  const ls0 = g => { if ('letterSpacing' in g) g.letterSpacing = '0px'; };
  const scaleAbout = (g, x, y, kx, ky) => { g.translate(x, y); g.scale(kx, ky == null ? kx : ky); g.translate(-x, -y); };
  const cuesOf = (name, o) => Object.assign({}, CUES[name], (o && o.cues) || {});
  const lerpRect = (a, b, u) => ({ x: lerp(a.x, b.x, u), y: lerp(a.y, b.y, u), w: lerp(a.w, b.w, u), h: lerp(a.h, b.h, u) });

  // type in a BDR role, written exactly as given (BDR.label upper-cases some roles); joins BDR's edge guard and text log
  function type(g, s, x, y, o) {
    o = o || {}; g.save(); const px = BDR.font(g, o.role || 'value', o.size); g.textBaseline = 'alphabetic'; g.textAlign = 'left';
    const w = g.measureText(s).width, x0 = o.align === 'center' ? x - w / 2 : o.align === 'right' ? x - w : x;
    const ea = BDR.edgeAlpha(g, x0, y - px * 0.75, w, px, s);
    if (ea > 0) { g.globalAlpha *= ea; g.fillStyle = C_(o.colour, 'ink'); g.fillText(s, x0, y); }
    ls0(g); g.restore();
    return { x: x0, y: y - px * 0.75, w, h: px };
  }
  function measure(g, s, role, size) { g.save(); BDR.font(g, role, size); const w = g.measureText(s).width; ls0(g); g.restore(); return w; }

  // design space (1920 x 1080 inside box, drifted by z about piv) -> output px
  function mapper(box, z, piv) {
    box = box || FRAME; z = z || 1; piv = piv || { x: 960, y: 540 };
    const sx = box.w / W, sy = box.h / H, X = x => box.x + (piv.x + (x - piv.x) * z) * sx, Y = y => box.y + (piv.y + (y - piv.y) * z) * sy;
    const M = {
      k: z * sx, pt: p => p && ({ x: X(p.x), y: Y(p.y) }), rect: r => r && ({ x: X(r.x), y: Y(r.y), w: r.w * z * sx, h: r.h * z * sy }),
      inv: r => r && ({ x: piv.x + ((r.x - box.x) / sx - piv.x) / z, y: piv.y + ((r.y - box.y) / sy - piv.y) / z, w: (r.w || 0) / (z * sx), h: (r.h || 0) / (z * sy) }),
    };
    M.fixed = { pt: p => p && ({ x: box.x + p.x * sx, y: box.y + p.y * sy }), rect: r => r && ({ x: box.x + r.x * sx, y: box.y + r.y * sy, w: r.w * sx, h: r.h * sy }) };
    return M;
  }
  // The stepped drift (BDR's boards never sit frozen): a zoom of at most 3% on 2s, about the board's centre; the source
  // card is drawn outside it. o.drift: false = none, a number = the zoom itself, {t0, t1, max} = from t0 to t1 (s).
  function driftZ(o, t, t0, t1) {
    const d = o.drift;
    if (d === false || d === 0 || t == null) return 1;
    if (typeof d === 'number') return d;
    const a = d && d.t0 != null ? d.t0 : t0, b = d && d.t1 != null ? d.t1 : t1, max = d && d.max != null ? d.max : 0.03;
    return 1 + max * clamp((D(t) / 12 - a) / Math.max(1e-6, b - a), 0, 1);
  }

  // a prop: origin (x, y), scale s, opts.rot (rad), opts.lw (output px), opts.ink; anchors come back in output px
  function mapA(a, P, s) {
    if (a == null) return a;
    if (Array.isArray(a)) return a.map(v => mapA(v, P, s));
    if (typeof a === 'object') {
      if (typeof a.x === 'number' && typeof a.y === 'number') { const q = Object.assign({}, a, P(a)); for (const k of ['w', 'h', 'r']) if (typeof a[k] === 'number') q[k] = a[k] * s; return q; }
      const o = {}; for (const k in a) o[k] = mapA(a[k], P, s); return o;
    }
    return a;
  }
  function prop(g, x, y, s, o, fn) {
    o = o || {}; s = s || 1;
    g.save(); g.translate(x, y); if (o.rot) g.rotate(o.rot); g.scale(s, s);
    g.lineCap = 'round'; g.lineJoin = 'round';
    const lw = (o.lw != null ? o.lw : LW) / s, ink = C_(o.ink, 'ink'); g.lineWidth = lw; g.strokeStyle = ink;
    let a; try { a = fn(lw, ink) || {}; } finally { g.restore(); }
    const cs = Math.cos(o.rot || 0), sn = Math.sin(o.rot || 0);
    return mapA(a, p => ({ x: x + (p.x * cs - p.y * sn) * s, y: y + (p.x * sn + p.y * cs) * s }), s);
  }
  // flat fill, thin ink line
  const paint = (g, fill, stroke) => { if (fill) { g.fillStyle = fill; g.fill(); } if (stroke !== false) g.stroke(); };

  // one pictogram person, BDR.person's proportions (feet at x, y; h tall); halo = a line in that colour round each part,
  // so one person in front of another stays one person
  function person(g, x, y, h, o) {
    o = o || {}; const hr = h * 0.17, bw = h * 0.5, bh = h * 0.56;
    g.save(); g.lineJoin = 'round';
    const body = () => { g.beginPath(); g.moveTo(x - bw / 2, y); g.lineTo(x - bw / 2, y - bh + bw * 0.42); g.arc(x, y - bh + bw * 0.5, bw / 2, Math.PI, 0); g.lineTo(x + bw / 2, y); g.closePath(); };
    const head = () => { g.beginPath(); g.arc(x, y - bh - hr * 1.25, hr, 0, TAU); };
    if (o.outline) { g.strokeStyle = C_(o.line, 'forest'); g.lineWidth = o.lw || Math.max(1.5, h * 0.06); if (o.fill) { g.fillStyle = C_(o.fill); body(); g.fill(); head(); g.fill(); } body(); g.stroke(); head(); g.stroke(); }
    else {
      if (o.halo) { g.strokeStyle = C_(o.halo); g.lineWidth = o.haloW || Math.max(3, h * 0.05); body(); g.stroke(); head(); g.stroke(); }
      g.fillStyle = C_(o.fill, 'forest'); body(); g.fill(); head(); g.fill();
    }
    g.restore();
    return { head: { x, y: y - bh - hr * 1.25, r: hr }, top: y - bh - hr * 2.25, w: bw };
  }

  // ================================================================== SOURCE CARDS (BDR's card; STORY.md's strings)
  // BDR.sourceCard writes "[n] Authors (Year), Journal"; this film's cards read "Authors (Year) · Journal", so the card
  // is drawn here with BDR's measures (62 px high, 22 px padding, an 8 px bar, Lato 700 / 400 at 26 px, wiping in from
  // the left over 2 drawings, whole words only). The bar is forest: ochre belongs to the Relief Machine in this film.
  const SRC = {
    A: { text: TEXT.sourceA, units: [['Hackmann,', 1], ['Clark', 1], ['& McManus', 1], ['(2000)', 1], ['· Behaviour Research and Therapy', 0]] },
    B: { text: TEXT.sourceB, units: [['Lovibond,', 1], ['Mitchell,', 1], ['Minard,', 1], ['Brady', 1], ['& Menzies', 1], ['(2009)', 1], ['· Behaviour Research and Therapy', 0]] },
    D: { text: TEXT.sourceD, units: [['Brooks', 1], ['(2014)', 1], ['· Journal of Experimental Psychology: General', 0], ['· Study 1', 0]] },
  };
  for (const k in SRC) if (SRC[k].units.map(u => u[0]).join(' ') !== SRC[k].text) throw new Error('research.js: source card ' + k + ' does not spell its string');
  function sourceCard(g, which, x, y, o) {
    o = o || {}; const S = SRC[which]; if (!S) throw new Error('POPW.ep02.sourceCard: which is A | B | D');
    x = x == null ? 96 : x; y = y == null ? 54 : y;
    const t = o.t, s = o.scale || 1, pad = 22, bar = 8, h = 62;
    g.save(); g.textBaseline = 'alphabetic'; g.textAlign = 'left';
    // lay the units out: a word space between them, each in its own weight
    BDR.font(g, 'source'); const spB = g.measureText('a a').width - 2 * g.measureText('a').width;
    let cx = bar + pad; const U = S.units.map(([str, bold], i) => {
      BDR.font(g, bold ? 'source' : 'sourceJ'); const w = g.measureText(str).width, u = { str, bold, x: cx, w, i }; cx += w + spB; return u;
    });
    const w = cx - spB + pad + 8, box = { x, y, w: w * s, h: h * s };
    if (t != null && D(t) < 0) { ls0(g); g.restore(); return Object.assign(box, { shown: 0 }); }
    g.translate(x, y); g.scale(s, s);
    const ea = BDR.edgeAlpha(g, 0, 0, w, h, S.text); if (ea <= 0) { ls0(g); g.restore(); return Object.assign(box, { shown: 0 }); }
    g.globalAlpha *= ea;
    if (o.pulse && o.pulse !== 1) scaleAbout(g, 0, h / 2, o.pulse);
    const k = t == null ? 1 : prog(t, 0, 2);
    g.beginPath(); g.rect(-2, -2, (w + 4) * k, h + 4); g.clip();
    g.fillStyle = C_(o.fill, 'line'); rr(g, 0, 0, w, h, 6); g.fill();
    g.fillStyle = C_(o.bar, 'forest'); g.fillRect(0, 0, bar, h);
    const edge = -2 + (w + 4) * k - 2, rev = o.reveal || [];
    let shown = 0, newest = null;
    for (const u of U) {
      if (k < 1 && u.x + u.w > edge) continue;                            // never a partial word while it wipes on
      if (rev[u.i] != null && t != null && D(t) < D(rev[u.i])) continue;  // a unit held back for its word
      BDR.font(g, u.bold ? 'source' : 'sourceJ'); g.fillStyle = C_(o.ink, 'ink'); g.fillText(u.str, u.x, 41); shown++;
      if (rev[u.i] != null && t != null && (!newest || D(rev[u.i]) >= D(rev[newest.i]))) newest = u;
    }
    // a reading mark under the unit that has just arrived (it stays until the next arrives, 14 drawings at most)
    if (o.mark !== false && newest && D(t) - D(rev[newest.i]) < 14) { g.fillStyle = C_(o.bar, 'forest'); g.fillRect(newest.x, 49, newest.w * prog(t, rev[newest.i], 2), 4); }
    ls0(g); g.restore();
    return Object.assign(box, { shown, text: S.text });
  }
  sourceCard.TEXT = { A: TEXT.sourceA, B: TEXT.sourceB, D: TEXT.sourceD };
  sourceCard.UNITS = { A: SRC.A.units.map(u => u[0]), B: SRC.B.units.map(u => u[0]), D: SRC.D.units.map(u => u[0]) };

  // ------------------------------------------------------------------ cue defaults and build orders (BDR.CUES / BDR.BUILD's manner)
  const CUES = {
    // row 28-29, seconds since the display opens
    studyD: { open: 0, source: 0.5, axis: 1.0, title: 1.5, excited: 6.0, anxious: 8.25, none: 10.5, note: 12.0, highest: 15.0,
      close: 22.0, question: 22.5, scale: 23.0, finding: 25.5 },
  };
  const BUILD = {
    studyD: ['(from: the console\'s screen rect) the display opens out of the console over 4 drawings; cream, BDR\'s look.',
      'Source card D wipes in at (96, 54). Axis 0-100% and hairline grid draw (4 drawings); MEAN ACCURACY tag.',
      'One group per clause, in the order the narration names them: EXCITED (bar grows 4 drawings, no overshoot, 80.52% lands whole), ANXIOUS 52.98%, NO STATEMENT 69.27%. Bar heights are the numbers on the 0-100% axis.',
      'The small line 113 students · one song · one study joins; cue highest = a 2-drawing pop on 80.52%. HOLD: let the viewer read the scores (the script gives 2 s of silence).',
      'close: the bars sink and the chart goes (4 drawings); the source card stays.',
      'question: How anxious did you feel? (no quote marks); scale: seven empty circles (the rating scale, no numbers).',
      'finding: No clear difference in reported anxiety (words, a forest plate). marks (opt-in) puts the three group means on the scale.'],
  };

  // ================================================================== STUDY D: the score display (Brooks 2014, Study 1)
  const DAX = { x0: 470, x1: 1730, y0: 800, y1: 290, bw: 200 };
  const dY = v => DAX.y0 - (DAX.y0 - DAX.y1) * v / 100;
  const dX = i => DAX.x0 + (DAX.x1 - DAX.x0) / 3 * (i + 0.5);
  // reported anxiety, group means on the 7-point scale (REVIEW_draft02.md, from the paper): drawn only with opts.marks
  const D_ANX = [4.81, 4.92, 4.97];
  function studyD(g, box, o) {
    o = o || {}; const c = cuesOf('studyD', o), t = o.t, bx = box || FRAME;
    const z = driftZ(o, t, c.axis == null ? 1 : c.axis, c.close == null ? 24 : c.close), piv = { x: 1100, y: 545 }, M = mapper(bx, z, piv);
    const A = { panel: { x: bx.x, y: bx.y, w: bx.w, h: bx.h }, bars: [], open: 1 };
    // opening out of the console's screen: the cream panel grows from o.from to the box (nothing is written until it is open)
    const kOpen = o.open != null ? clamp(o.open, 0, 1) : o.from ? prog(t, c.open, 4) : 1;
    const ink = C_(o.ink, 'ink');
    if (kOpen < 1) {
      if (kOpen <= 0 && o.open == null && !at(t, c.open)) return Object.assign(A, { open: 0, panel: o.from });
      const r = lerpRect(o.from || bx, bx, kOpen);
      g.save(); g.fillStyle = C_(o.bg, 'cream'); g.strokeStyle = ink; g.lineWidth = o.lw || LW; g.lineJoin = 'round';
      rr(g, r.x, r.y, r.w, r.h, 8 * (1 - kOpen)); g.fill(); g.stroke(); g.restore();
      return Object.assign(A, { open: kOpen, panel: r });
    }
    const closing = since(t, c.close), kc = closing < 0 ? 0 : prog(t, c.close, 4), shut = closing >= 4;
    BDR.within(g, bx, () => {
      if (o.bg !== false) { g.fillStyle = C_(o.bg, 'cream'); g.fillRect(0, 0, W, H); }
      g.save(); scaleAbout(g, piv.x, piv.y, z);
      if (!shut) {
        // hairline grid and ticks, 0 to 100%
        const ka = prog(t, c.axis, 4) * (1 - kc);
        [0, 25, 50, 75, 100].forEach((v, i) => {
          const y = dY(v); g.fillStyle = v === 0 ? TOK.forest : TOK.grid; g.fillRect(DAX.x0, y - (v === 0 ? 1.5 : 0.75), (DAX.x1 - DAX.x0) * ka, v === 0 ? 3 : 1.5);
          if (ka >= 1) type(g, TEXT.ticks[i], DAX.x0 - 20, y + 9, { role: 'tick', size: 26, align: 'right', colour: TOK.soft });
        });
        if (o.title !== false && at(t, c.title) && closing < 0) BDR.tag(g, TEXT.title, 1100, 205, { kind: 'solid', colour: TOK.forest, align: 'center', size: 32, t: t == null ? null : t - c.title });
        TEXT.bars.forEach((b, i) => {
          const cue = c[b.key], cx = dX(i), v = parseFloat(b.value), lt = c.labels != null && typeof c.labels === 'object' ? c.labels[b.key] : c.labels, lab = lt != null ? Math.min(lt, cue == null ? 1e9 : cue) : cue;
          if (at(t, cue)) {
            const k = prog(t, cue, 4), top = dY(v * k * (1 - kc)), r = Math.min(8, (DAX.y0 - top) / 2);
            if (DAX.y0 - top > 0.5) {
              g.fillStyle = C_(o.barColour, 'forest'); g.beginPath(); g.moveTo(cx - DAX.bw / 2, DAX.y0); g.lineTo(cx - DAX.bw / 2, top + r); g.quadraticCurveTo(cx - DAX.bw / 2, top, cx - DAX.bw / 2 + r, top);
              g.lineTo(cx + DAX.bw / 2 - r, top); g.quadraticCurveTo(cx + DAX.bw / 2, top, cx + DAX.bw / 2, top + r); g.lineTo(cx + DAX.bw / 2, DAX.y0); g.closePath(); g.fill();
            }
            A.bars[i] = { key: b.key, value: v, rect: { x: cx - DAX.bw / 2, y: top, w: DAX.bw, h: DAX.y0 - top }, top: { x: cx, y: top } };
            if (k >= 1 && closing < 0) {   // the value lands whole, once the bar has stopped (never a counting number)
              const vk = beat(t, [].concat(b.key === 'excited' ? [c.highest] : [], (o.beats && o.beats[b.key]) || []));
              g.save(); scaleAbout(g, cx, top - 48, vk); A.bars[i].valueBox = type(g, b.value, cx, top - 22, { role: 'value', size: 72, align: 'center', colour: ink }); g.restore();
            }
          }
          if (at(t, lab) && closing < 2) { const lk = pop(t, lab); g.save(); scaleAbout(g, cx, DAX.y0 + 48, lk); BDR.label(g, b.label, cx, DAX.y0 + 62, { role: 'cat', size: 40, align: 'center', colour: TOK.forest }); g.restore(); }
        });
        if (o.note !== false && at(t, c.note) && closing < 0) A.note = type(g, TEXT.note, 1100, 932, { role: 'note', size: 34, align: 'center', colour: ink });
      } else A.anxiety = anxietyDraw(g, 960, 520, 1, { t, cues: c, marks: o.marks, ink });
      g.restore();
      if (o.source !== false && at(t, c.source)) A.source = sourceCard(g, 'D', 96, 54, { t: t == null ? null : t - c.source, pulse: o.sourcePulse, scale: o.cardScale });
    });
    if (o.edge) { g.save(); g.strokeStyle = ink; g.lineWidth = o.lw || LW; g.lineJoin = 'round'; g.strokeRect(bx.x, bx.y, bx.w, bx.h); g.restore(); }
    // anchors in output px
    const out = { open: 1, shut, panel: A.panel, axis: M.rect({ x: DAX.x0, y: DAX.y1, w: DAX.x1 - DAX.x0, h: DAX.y0 - DAX.y1 }), zero: M.pt({ x: DAX.x0, y: DAX.y0 }).y,
      bars: Array.from(A.bars, b => b ? { key: b.key, value: b.value, rect: M.rect(b.rect), top: M.pt(b.top), valueBox: M.rect(b.valueBox) } : null),
      note: M.rect(A.note), source: A.source ? M.fixed.rect(A.source) : null };
    if (A.anxiety) for (const kk of ['question', 'scale', 'finding']) out[kk] = M.rect(A.anxiety[kk]);
    return out;
  }
  // the question, the seven-point scale and the finding, centred on (cx, cy); s scales it (1: the question is 84 px)
  function anxietyDraw(g, cx, cy, s, o) {
    const t = o.t, c = o.cues, ink = C_(o.ink, 'ink'), A = {};
    g.save(); g.translate(cx, cy); g.scale(s, s); g.lineJoin = 'round'; g.lineCap = 'round';
    if (at(t, c.question)) { const k = pop(t, c.question, [1.06, 0.985]); g.save(); scaleAbout(g, 0, -90, k); A.question = type(g, TEXT.question, 0, -60, { role: 'value', size: 84, align: 'center', colour: ink }); g.restore(); }
    const sx = i => (i - 3) * 116, sy = 70;
    if (o.scale !== false && at(t, c.scale)) {   // seven empty circles, one a drawing, left to right: a rating scale without numbers
      const n = Math.min(7, since(t, c.scale) + 1);
      g.strokeStyle = TOK.grid; g.lineWidth = 4; if (n > 1) seg(g, sx(0), sy, sx(n - 1), sy);
      for (let i = 0; i < n; i++) { g.beginPath(); g.arc(sx(i), sy, 23, 0, TAU); g.fillStyle = TOK.paper; g.fill(); g.strokeStyle = ink; g.lineWidth = 3.5; g.stroke(); }
      A.scale = { x: sx(0) - 23, y: sy - 23, w: sx(6) - sx(0) + 46, h: 46 };
      if (o.marks && at(t, c.finding)) {   // opt-in: the three groups' mean ratings, where the paper puts them (they all but coincide)
        const kk = prog(t, c.finding, 3);
        D_ANX.forEach((v, i) => { const x = lerp(sx(0), sx(6), (v - 1) / 6), y = sy + 52 + i * 22 - (1 - kk) * 30; g.fillStyle = TOK.forest; g.beginPath(); g.arc(x, y, 9, 0, TAU); g.fill(); });
      }
    }
    if (at(t, c.finding)) {   // the finding in words, on a forest plate (BDR's solid tag: measured)
      const fy = o.marks ? 250 : 220, k = pop(t, c.finding, [0.92, 1.04]), w = measure(g, TEXT.finding, 'count', 52), bw = w + 84, bh = 96;
      g.save(); scaleAbout(g, 0, fy, k);
      const ea = BDR.edgeAlpha(g, -bw / 2, fy - bh / 2, bw, bh, TEXT.finding);
      if (ea > 0) { g.globalAlpha *= ea; g.fillStyle = TOK.forest; rr(g, -bw / 2, fy - bh / 2, bw, bh, bh / 2); g.fill(); type(g, TEXT.finding, 0, fy + 18, { role: 'count', size: 52, align: 'center', colour: TOK.line }); }
      g.restore(); A.finding = { x: -bw / 2, y: fy - bh / 2, w: bw, h: bh };
    }
    g.restore();
    const R = r => r ? ({ x: cx + r.x * s, y: cy + r.y * s, w: r.w * s, h: r.h * s }) : null;
    return { question: A.question ? { x: cx + (A.question.x) * s, y: cy + A.question.y * s, w: A.question.w * s, h: A.question.h * s } : null, scale: R(A.scale), finding: R(A.finding) };
  }
  // the same question and finding on their own (a card to stand beside the console): centre (x, y), scale s
  function anxietyCard(g, x, y, s, o) {
    o = o || {}; s = s || 1; const c = Object.assign({ card: 0, question: 0.25, scale: 0.75, finding: 3.0 }, o.cues || {}), t = o.t;
    if (!at(t, c.card)) return null;
    const w = 1380 * s, h = (o.marks ? 560 : 500) * s, r = { x: x - w / 2, y: y - h / 2, w, h };
    if (o.card !== false) { g.save(); g.fillStyle = C_(o.bg, 'cream'); g.strokeStyle = C_(o.ink, 'ink'); g.lineWidth = o.lw || LW; g.lineJoin = 'round'; rr(g, r.x, r.y, r.w, r.h, 14 * s); g.fill(); g.stroke(); g.restore(); }
    return Object.assign(anxietyDraw(g, x, y - 20 * s, s, { t, cues: c, marks: o.marks, ink: o.ink, scale: o.scale }), { card: r });
  }

  // ================================================================== the karaoke console (invented: a plain box, a small screen, a microphone on a hook)
  // origin = the middle of its base on the counter. No logo, no song, no lyric, no real console's shape.
  function karaoke(g, x, y, s, o) {
    o = o || {};
    return prop(g, x, y, s, o, (lw, ink) => {
      const d = D(o.t), scr = o.screen || 'idle';
      // plinth and cabinet
      rr(g, -168, -24, 336, 24, 5); paint(g, TOK.nightDeep);
      rr(g, -150, -384, 300, 362, [30, 30, 6, 6]); paint(g, TOK.slate);
      // fascia and the small screen
      rr(g, -122, -356, 244, 156, 14); paint(g, TOK.slatePale);
      const S = { x: -94, y: -338, w: 188, h: 120 };
      rr(g, S.x, S.y, S.w, S.h, 8); paint(g, scr === 'off' ? TOK.nightDeep : TOK.paper);
      if (scr === 'idle') {   // listening: a row of plain ticks about a middle line, stepping every other drawing (not a chart)
        g.save(); g.strokeStyle = TOK.forest; g.lineWidth = 7; g.lineCap = 'round';
        for (let i = 0; i < 9; i++) { const hh = 6 + 30 * hash(i * 7 + 3, Math.floor(d / 2)) * (1 - Math.abs(i - 4) / 6); seg(g, S.x + 30 + i * 16, S.y + S.h / 2 - hh, S.x + 30 + i * 16, S.y + S.h / 2 + hh); }
        g.restore();
      } else if (scr === 'score') {   // the three scores, small, true to scale
        g.fillStyle = TOK.forest; TEXT.bars.forEach((b, i) => { const hh = 88 * parseFloat(b.value) / 100; g.fillRect(S.x + 36 + i * 44, S.y + S.h - 14 - hh, 28, hh); });
        g.fillRect(S.x + 22, S.y + S.h - 14, S.w - 44, 2.5);
      }
      // speaker slots, one dial, two keys
      for (let i = 0; i < 4; i++) { rr(g, -112, -168 + i * 30, 132, 12, 6); paint(g, TOK.nightDeep, false); }
      g.beginPath(); g.arc(78, -132, 30, 0, TAU); paint(g, TOK.cream); seg(g, 78, -132, 78 + 17, -132 - 17);
      rr(g, 50, -78, 24, 24, 4); paint(g, TOK.line); rr(g, 84, -78, 24, 24, 4); paint(g, TOK.line);
      // the hook on its right side, and the microphone hanging in it by its collar
      const mx = 196, hook = { x: mx, y: -296 };
      g.save(); g.lineWidth = lw * 3.2; g.strokeStyle = ink; g.beginPath(); g.moveTo(150, -306); g.lineTo(mx - 22, -306); g.lineTo(mx - 22, -288); g.moveTo(150, -306); g.stroke();
      g.lineWidth = lw * 1.4; g.strokeStyle = TOK.line; g.beginPath(); g.moveTo(152, -306); g.lineTo(mx - 22, -306); g.lineTo(mx - 22, -289); g.stroke(); g.restore();
      // cord: from the handle's foot, sagging back to the cabinet
      g.save(); g.lineWidth = lw * 1.5; g.beginPath(); g.moveTo(mx, -196); g.bezierCurveTo(mx + 4, -110, 196, -76, 150, -92); g.stroke(); g.restore();
      g.beginPath(); g.moveTo(mx - 11, -292); g.lineTo(mx + 11, -292); g.lineTo(mx + 8, -196); g.lineTo(mx - 8, -196); g.closePath(); paint(g, TOK.nightDeep);
      rr(g, mx - 16, -306, 32, 16, 4); paint(g, TOK.line);
      g.beginPath(); g.arc(mx, -332, 28, 0, TAU); paint(g, TOK.slatePale);
      g.save(); g.beginPath(); g.arc(mx, -332, 28, 0, TAU); g.clip(); g.lineWidth = lw * 0.6; for (let i = -3; i <= 3; i++) { seg(g, mx + i * 11 - 30, -362, mx + i * 11 + 30, -302); seg(g, mx + i * 11 + 30, -362, mx + i * 11 - 30, -302); } g.restore();
      g.beginPath(); g.arc(mx, -332, 28, 0, TAU); g.stroke();
      return { base: { x: 0, y: 0 }, top: { x: 0, y: -384 }, screen: S, mic: { x: mx, y: -332, r: 28 }, hook, body: { x: -150, y: -384, w: 300, h: 384 }, left: { x: -168, y: 0 }, right: { x: mx + 28, y: 0 }, footprint: { x: -168, y: -24, w: 336, h: 24 } };
    });
  }

  // ================================================================== STUDY B: the lab pieces (Lovibond et al. 2009)
  const SQC = { slate: TOK.slate, moss: TOK.moss, plum: TOK.plum, burnt: TOK.burnt };
  const SQ_ORDER = ['slate', 'moss', 'plum', 'burnt'];
  const sqCol = c => SQC[c] || C_(c, 'burnt');
  // one coloured square, centre (x, y). lit 0 = a dashed place; k = a pop; rays 1 | 2 = it has just lit (flat ticks, no glow)
  function labSquare(g, x, y, size, o) {
    o = o || {}; const col = sqCol(o.colour), ink = C_(o.ink, 'ink'), lw = o.lw != null ? o.lw : LW, k = o.k || 1, r = size * 0.07, lit = o.lit == null ? 1 : o.lit;
    g.save(); g.translate(x, y); g.scale(k, k); g.lineJoin = 'round'; g.lineCap = 'round'; g.lineWidth = lw / k;
    if (o.alpha != null) g.globalAlpha *= o.alpha;
    if (lit) { rr(g, -size / 2, -size / 2, size, size, r); g.fillStyle = col; g.fill(); g.strokeStyle = ink; g.stroke(); }
    else { g.setLineDash([size * 0.1, size * 0.075]); rr(g, -size / 2, -size / 2, size, size, r); g.strokeStyle = C_(o.ghost, 'soft'); g.stroke(); g.setLineDash([]); }
    if (lit && o.rays) {
      g.strokeStyle = ink; g.lineWidth = lw * 1.25 / k;
      for (let i = 0; i < 8; i++) { const a = i * TAU / 8, cs = Math.cos(a), sn = Math.sin(a), e = size / 2 / Math.max(Math.abs(cs), Math.abs(sn)), r0 = e + size * (0.08 + 0.05 * o.rays), r1 = r0 + size * 0.12; seg(g, cs * r0, sn * r0, cs * r1, sn * r1); }
    }
    g.restore();
    return { x: x - size / 2, y: y - size / 2, w: size, h: size };
  }
  // a shock: one small plain zigzag, centre (x, y), 44 x 80 at s = 1. ghost = dashed (expected, or not given)
  function shockMark(g, x, y, s, o) {
    o = o || {}; s = s || 1; const k = o.k || 1;
    g.save(); g.translate(x, y); if (o.rot) g.rotate(o.rot); g.scale(s * k, s * k); g.lineCap = 'round'; g.lineJoin = 'miter'; g.miterLimit = 6;
    if (o.alpha != null) g.globalAlpha *= o.alpha;
    g.strokeStyle = o.ghost ? (C_(o.ghostInk, 'soft')) : (C_(o.ink, 'ink')); g.lineWidth = (o.lw != null ? o.lw : LW) * (o.weight || 2.1) / (s * k);
    if (o.ghost) g.setLineDash([9, 7]);
    g.beginPath(); g.moveTo(13, -38); g.lineTo(-15, -3); g.lineTo(13, -9); g.lineTo(-13, 38); g.stroke();
    g.restore();
    return { x: x - 22 * s, y: y - 40 * s, w: 44 * s, h: 80 * s };
  }
  // the outcome slot: a dashed place where a shock would come. mark 'shock' | 'ghost' | null
  function outcomeSlot(g, x, y, size, o) {
    o = o || {}; const k = o.k || 1;
    g.save(); g.translate(x, y); g.scale(k, k); g.lineJoin = 'round'; g.lineCap = 'round';
    g.setLineDash([size * 0.1, size * 0.085]); g.strokeStyle = C_(o.ghostInk, 'soft'); g.lineWidth = (o.lw != null ? o.lw : LW) / k; rr(g, -size / 2, -size / 2, size, size, size * 0.16); g.stroke(); g.setLineDash([]);
    g.restore();
    if (o.mark) shockMark(g, x, y, size / 112 * k, { ghost: o.mark === 'ghost', ink: o.ink, lw: o.lw, alpha: o.markAlpha, k: o.markK, ghostInk: o.ghostInk });
    return { x: x - size / 2, y: y - size / 2, w: size, h: size };
  }
  // "then": a plain line and a chevron from (x0, y) to (x1, y); k 0-1 draws it on
  function thenMark(g, x0, x1, y, o) {
    o = o || {}; const k = o.k == null ? 1 : o.k; if (k <= 0) return;
    const xe = lerp(x0, x1, k), a = Math.min(13, Math.abs(x1 - x0) * 0.3) * (o.size || 1);
    g.save(); g.lineCap = 'round'; g.lineJoin = 'round'; g.strokeStyle = C_(o.ink, 'ink'); g.lineWidth = (o.lw != null ? o.lw : LW) * 1.15;
    g.beginPath(); g.moveTo(x0, y); g.lineTo(xe, y); if (k >= 1) { g.moveTo(x1 - a, y - a); g.lineTo(x1, y); g.lineTo(x1 - a, y + a); } g.stroke(); g.restore();
  }
  // the square lab button: origin = the middle of its base on the desk. press 0-1; ghost = a dashed place (no button)
  function labButton(g, x, y, s, o) {
    o = o || {};
    return prop(g, x, y, s, o, (lw) => {
      const p = clamp(o.press || 0, 0, 1), capH = lerp(42, 12, p), capTop = -52 - capH;
      const A = { top: { x: 0, y: capTop - 16 }, cap: { x: -48, y: capTop - 32, w: 96, h: 32 + capH }, base: { x: -80, y: -62, w: 160, h: 62 }, rest: { x: 0, y: -52 - 42 - 16 }, w: 160, h: 126 };
      if (o.alpha != null) g.globalAlpha *= o.alpha;
      if (o.ghost) {
        g.save(); g.setLineDash([11, 9]); g.strokeStyle = C_(o.ghostInk, 'soft'); rr(g, -80, -62, 160, 62, 6); g.stroke(); rr(g, -48, -126, 96, 64, 6); g.stroke(); g.restore();
        return A;
      }
      rr(g, -80, -34, 160, 34, 5); paint(g, TOK.soft);                         // the base: its front
      rr(g, -80, -62, 160, 30, 6); paint(g, TOK.rule);                         // and its top
      rr(g, -48, capTop, 96, capH + 8, 5); paint(g, C_(o.shade, 'forestDeep'));   // the cap: its front
      rr(g, -48, capTop - 32, 96, 34, 7); paint(g, C_(o.colour, 'forest'));    // and its square top
      return A;
    });
  }
  // a plain pointing hand (a pictogram, not the film's cast): the fingertip is (x, y); it points down, rot turns it about
  // the tip (positive = the cuff leans right). 104 x 292 at s = 1. halo = a ground colour to keep it clear of what it crosses
  function labFinger(g, x, y, s, o) {
    o = o || {};
    return prop(g, x, y, s, o, () => {
      const path = () => {
        g.beginPath(); g.roundRect(-17, -130, 34, 130, 17);                                    // the finger
        g.roundRect(-22, -214, 104, 92, 26);                                                   // the hand
        g.roundRect(18, -134, 22, 36, 11); g.roundRect(40, -134, 22, 30, 11); g.roundRect(61, -134, 21, 22, 10);   // three curled fingers
        g.roundRect(-42, -192, 34, 50, 17);                                                    // the thumb
        g.roundRect(2, -236, 62, 40, 6); g.roundRect(-8, -292, 82, 50, 8);                     // the wrist, and a cuff
      };
      if (o.alpha != null) g.globalAlpha *= o.alpha;
      if (o.halo) { path(); g.strokeStyle = C_(o.halo); g.lineWidth = 7; g.lineJoin = 'round'; g.stroke(); }
      path(); g.fillStyle = C_(o.colour, 'forest'); g.fill();
      return { tip: { x: 0, y: 0 }, wrist: { x: 33, y: -292 } };
    });
  }
  // a plain screen on a stand, centre (x, y) of the screen. turn 0 = its face, 1 = its back (0.5 = edge-on);
  // on the back: a socket under a small shock plate and a cable, 'in' or 'loose' (wob rocks the loose plug);
  // square = a colour name to show on the face, standTo = the y its foot rests on
  function labScreen(g, x, y, w, h, o) {
    o = o || {}; const ink = C_(o.ink, 'ink'), lw = o.lw != null ? o.lw : LW, turn = clamp(o.turn || 0, 0, 1);
    const sx = Math.max(0.05, Math.abs(Math.cos(turn * Math.PI))), back = turn > 0.5, foot = o.standTo != null ? o.standTo - y : h / 2 + h * 0.2 + 10;
    const loose = o.cable === 'loose', gx = w * 0.13, sy0 = h * 0.2;
    g.save(); g.translate(x, y); g.lineJoin = 'round'; g.lineCap = 'round'; g.strokeStyle = ink; g.lineWidth = lw;
    g.fillStyle = C_(o.bezel, ink); g.fillRect(-w * 0.05, h / 2 - 2, w * 0.1, foot - 8 - h / 2); rr(g, -w * 0.2, foot - 10, w * 0.4, 10, 4); g.fill();
    const cable = () => {   // the cable comes up through the desk behind the stand
      g.save(); g.scale(sx, 1); g.lineWidth = lw * 1.7;
      g.beginPath(); g.ellipse(gx, foot, 15, 5, 0, 0, TAU); g.fillStyle = ink; g.fill();
      if (!loose) { g.beginPath(); g.moveTo(gx, foot); g.bezierCurveTo(gx, foot - (foot - sy0) * 0.45, 0, sy0 + (foot - sy0) * 0.6, 0, sy0 + 30); g.stroke(); }
      else {
        const px = w * 0.36, py = foot - 13; g.beginPath(); g.moveTo(gx, foot); g.bezierCurveTo(gx, foot - 78, px - 86, foot - 86, px - 34, py); g.stroke();
        g.translate(px - 34, py); g.rotate((o.wob || 0) * 0.22 + 0.06); g.lineWidth = lw;
        rr(g, 0, -13, 40, 26, 5); g.fillStyle = TOK.rule; g.fill(); g.stroke(); g.lineWidth = lw * 1.6; seg(g, 40, -6, 56, -6); seg(g, 40, 6, 56, 6);
      }
      g.restore();
    };
    if (sx < 0.95) { g.fillStyle = C_(o.bezel, ink); const dw = 18 * (1 - sx); g.fillRect(sx * w / 2 - 1, -h / 2 + 8, dw, h - 16); }   // its side, while it turns
    g.save(); g.scale(sx, 1); g.lineWidth = lw;
    if (!back) {
      rr(g, -w / 2, -h / 2, w, h, 12); g.fillStyle = C_(o.bezel, ink); g.fill();
      const b = Math.max(9, w * 0.04); rr(g, -w / 2 + b, -h / 2 + b, w - 2 * b, h - 2 * b, 5); g.fillStyle = C_(o.screen, 'paper'); g.fill();
    } else {
      rr(g, -w / 2, -h / 2, w, h, 12); paint(g, TOK.soft);
      rr(g, -w * 0.34, -h * 0.36, w * 0.68, h * 0.4, 8); g.stroke();
      for (let i = 0; i < 4; i++) seg(g, -w * 0.2, -h * 0.28 + i * h * 0.075, w * 0.2, -h * 0.28 + i * h * 0.075);
      rr(g, -30, sy0 - 4, 60, 34, 5); g.fillStyle = ink; g.fill();
      if (loose) { g.fillStyle = TOK.paper; g.beginPath(); g.arc(-10, sy0 + 13, 4.5, 0, TAU); g.arc(10, sy0 + 13, 4.5, 0, TAU); g.fill(); }
      else { rr(g, -17, sy0 + 4, 34, 30, 5); g.fillStyle = TOK.rule; g.fill(); g.stroke(); }
      rr(g, 52, sy0 - 8, 44, 44, 5); g.fillStyle = TOK.paper; g.fill(); g.stroke();
    }
    g.restore();
    if (back) { shockMark(g, 74 * sx, sy0 + 14, 0.42 * Math.max(sx, 0.3), { ink, lw: lw * 0.9 }); cable(); }
    let sq = null;
    if (!back && o.square && (o.lit == null || o.lit)) { const sz = o.squareSize || Math.min(w, h) * 0.5; g.save(); g.scale(sx, 1); sq = labSquare(g, 0, 0, sz, { colour: o.square, k: o.k, rays: o.rays, ink, lw }); g.restore(); sq = { x: x + sq.x * sx, y: y + sq.y, w: sq.w * sx, h: sq.h }; }
    g.restore();
    return { rect: { x: x - w / 2, y: y - h / 2, w, h }, centre: { x, y }, square: sq, foot: { x, y: y + foot }, back, plug: { x: x + (w * 0.36 - 10) * sx, y: y + foot - 13 }, socket: { x, y: y + sy0 + 13 } };
  }
  // a thought bubble, centre (x, y); to = the head it rises from (three puffs). k = a pop. -> the room inside it
  function thoughtBubble(g, x, y, w, h, o) {
    o = o || {}; const ink = C_(o.ink, 'ink'), lw = o.lw != null ? o.lw : LW, k = o.k == null ? 1 : o.k, n = o.lobes || 10;
    const lobe = Math.min(w, h) * 0.21, rx = w / 2 - lobe, ry = h / 2 - lobe;
    g.save(); g.lineJoin = 'round'; g.lineCap = 'round'; g.fillStyle = C_(o.fill, 'paper'); g.strokeStyle = ink;
    if (o.to) {
      const dx = x - o.to.x, dy = y - o.to.y, L = Math.hypot(dx, dy) || 1, ux = dx / L, uy = dy / L, edge = L - 1 / Math.hypot(ux / (w / 2), uy / (h / 2));
      [[0.14, 6], [0.42, 10], [0.74, 15]].forEach(([u, r], i) => { if (o.puffs != null && i >= o.puffs) return; g.lineWidth = lw; g.beginPath(); g.arc(o.to.x + ux * edge * u, o.to.y + uy * edge * u, r, 0, TAU); g.fill(); g.stroke(); });
    }
    if (k > 0) {
      g.translate(x, y); g.scale(k, k);
      const lobes = () => { g.beginPath(); for (let i = 0; i < n; i++) { const a = i / n * TAU + 0.2, cx = Math.cos(a) * rx, cy = Math.sin(a) * ry; g.moveTo(cx + lobe, cy); g.arc(cx, cy, lobe, 0, TAU); } };
      g.lineWidth = 2 * lw / k; lobes(); g.stroke(); lobes(); g.fill(); g.beginPath(); g.ellipse(0, 0, rx, ry, 0, 0, TAU); g.fill();
    }
    g.restore();
    return { x: x - rx, y: y - ry, w: rx * 2, h: ry * 2 };
  }
  // The square folding into a target rect (the phone's delete button): the right half folds over the left, the lower
  // half folds up, the quarter settles into the target's shape. u 0 = the square `from`, u 1 = exactly `to`.
  function foldSquare(g, from, to, u, o) {
    o = o || {}; u = clamp(u, 0, 1); const col = sqCol(o.colour), back = C_(o.back, 'burntDeep'), ink = C_(o.ink, 'ink'), lw = o.lw != null ? o.lw : LW;
    g.save(); g.lineJoin = 'round'; g.lineCap = 'round'; g.strokeStyle = ink; g.lineWidth = lw;
    const R = (x, y, w, h, fill, r) => { if (Math.abs(w) < 0.75 || Math.abs(h) < 0.75) return; rr(g, Math.min(x, x + w), Math.min(y, y + h), Math.abs(w), Math.abs(h), r || 0); g.fillStyle = fill; g.fill(); g.stroke(); };
    let Q;
    if (u <= 0) { Q = { x: from.x, y: from.y, w: from.w, h: from.h }; R(Q.x, Q.y, Q.w, Q.h, col, from.w * 0.07); }
    else {
      Q = lerpRect({ x: from.x, y: from.y, w: from.w / 2, h: from.h / 2 }, to, ease(u));
      const v1 = clamp(u / 0.4, 0, 1), v2 = clamp((u - 0.4) / 0.4, 0, 1), v3 = clamp((u - 0.8) / 0.2, 0, 1), r0 = Math.min(Q.w, Q.h) * 0.07;
      if (v1 < 1) { R(Q.x, Q.y, Q.w, Q.h * 2, col, r0); const fw = Q.w * Math.cos(Math.PI * v1); R(Q.x + Q.w, Q.y, fw, Q.h * 2, fw >= 0 ? col : back, r0); }
      else if (v2 < 1) { R(Q.x, Q.y, Q.w, Q.h, col, r0); const fh = Q.h * Math.cos(Math.PI * v2); R(Q.x, Q.y + Q.h, Q.w, fh, fh >= 0 ? col : back, r0); }
      else R(Q.x, Q.y, Q.w, Q.h, col, lerp(r0, o.r != null ? o.r : Math.min(to.w, to.h) * 0.2, v3));
    }
    g.restore();
    return Q;
  }

  // ------------------------------------------------------------------ row 17 (and "You do. No shock."): one square, one button
  CUES.studyBSquare = { light: 0.25, means: 2.2, button: 4.5, ask: 6.5, press: 9.0, noShock: 10.0 };
  BUILD.studyBSquare = ['A dashed place; light: one coloured square lights (a 2-drawing pop, flat ticks).',
    'means: a line and a chevron to a dashed slot, and the shock lands in it: this square means a shock.',
    'button: the square lab button pops in on its base. ask: a plain finger comes in over it and hovers, undecided (a bob every 3 drawings): HOLD here for the script\'s second on the button.',
    'press: the finger goes down, the cap sinks (held 6 drawings, then it lifts). noShock: the shock mark goes dashed and the slot pulses: no shock.'];
  function studyBSquare(g, box, o) {
    o = o || {}; const c = cuesOf('studyBSquare', o), t = o.t, bx = box || FRAME, dark = !!o.dark, ink = C_(o.ink, dark ? 'line' : 'ink'), lw = o.lw != null ? o.lw : LW;
    const z = driftZ(o, t, c.light, (c.noShock == null ? 10 : c.noShock) + 3), piv = { x: 960, y: 540 }, M = mapper(bx, z, piv);
    const SQ = { x: 520, y: 400, size: 330 }, SL = { x: 1010, y: 400, size: 220 }, BTN = { x: 1400, y: 890, s: 1.45 };
    const ghostInk = dark ? TOK.mossPale : TOK.soft, noBg = o.bg === false || (dark && !o.bg);
    const A = {};
    BDR.within(g, bx, () => {
      if (!noBg) { g.fillStyle = C_(o.bg, 'cream'); g.fillRect(0, 0, W, H); }
      g.save(); scaleAbout(g, piv.x, piv.y, z);
      const lit = at(t, c.light), dl = since(t, c.light);
      A.square = labSquare(g, SQ.x, SQ.y, SQ.size, { colour: o.colour || 'burnt', lit, k: lit ? pop(t, c.light) : 1, rays: lit && dl < 2 ? dl + 1 : 0, ink, lw, ghost: ghostInk });
      if (at(t, c.means)) {
        thenMark(g, SQ.x + SQ.size / 2 + 34, SL.x - SL.size / 2 - 34, SQ.y, { k: prog(t, c.means, 2), ink, lw, size: 1.5 });
        if (since(t, c.means) >= 2) {
          const gone = at(t, c.noShock), dn = since(t, c.noShock);
          A.slot = outcomeSlot(g, SL.x, SL.y, SL.size, { mark: gone ? 'ghost' : 'shock', k: gone ? pop(t, c.noShock, [1.1, 1.04]) : 1, markK: gone ? 1 : pop(t, c.means + 2 / 12), ink, lw, ghostInk });
          if (gone && dn < 2) { g.save(); g.strokeStyle = ink; g.lineWidth = lw; g.lineCap = 'round'; for (let i = 0; i < 6; i++) { const a = i * TAU / 6 + 0.5, r0 = SL.size * (0.74 + 0.08 * dn), r1 = r0 + 22; seg(g, SL.x + Math.cos(a) * r0, SL.y + Math.sin(a) * r0, SL.x + Math.cos(a) * r1, SL.y + Math.sin(a) * r1); } g.restore(); }
        }
      }
      if (at(t, c.button)) {
        const dp = since(t, c.press), down = dp >= 1 && dp < 7 ? 1 : dp === 0 ? 0.5 : 0;
        const b = labButton(g, BTN.x, BTN.y, BTN.s * pop(t, c.button), { press: down, ink, lw, colour: o.buttonColour ? C_(o.buttonColour) : dark ? TOK.cream : null, shade: o.buttonShade ? C_(o.buttonShade) : dark ? TOK.grid : null });
        A.button = b;
        if (at(t, c.ask)) {
          const da = since(t, c.ask), hover = { x: b.rest.x, y: b.rest.y - 74 };
          let tip;
          if (dp >= 0 && dp < 7) tip = dp === 0 ? { x: b.rest.x, y: lerp(hover.y, b.top.y, 0.6) } : b.top;
          else if (da < 3) { const u = easeOut((da + 1) / 4); tip = { x: lerp(hover.x + 110, hover.x, u), y: lerp(hover.y - 150, hover.y, u) }; }
          else tip = { x: hover.x, y: hover.y - (dp >= 7 ? 0 : (Math.floor(da / 3) % 2) * 10) };
          labFinger(g, tip.x, tip.y, 1.3, { rot: 0.3, colour: o.fingerColour ? C_(o.fingerColour) : dark ? TOK.line : null, halo: noBg ? null : C_(o.bg, 'cream') }); A.finger = tip;
        }
      }
      g.restore();
    });
    return { square: M.rect(A.square), slot: M.rect(A.slot), button: A.button ? { top: M.pt(A.button.top), cap: M.rect(A.button.cap), base: M.rect(A.button.base) } : null, finger: M.pt(A.finger) };
  }

  // ------------------------------------------------------------------ row 18: two identical screens turn round and back
  CUES.studyBScreens = { in: 0, turn: 1.0, cable: 2.4, back: 5.0, same: 6.5 };
  BUILD.studyBScreens = ['Two identical screens on one desk line, each showing the square, each with its button.',
    'turn: both turn round (6 drawings, the right one a drawing behind): the backs show a socket under a small shock plate; one cable is in, one lies loose on the desk.',
    'cable: the loose plug rocks (4 drawings, two ticks). HOLD.', 'back: both turn back (6 drawings). same: both squares pop once: from the seat they look exactly the same.'];
  const TURN = [0.15, 0.33, 0.47, 0.67, 0.85, 1];
  function studyBScreens(g, box, o) {
    o = o || {}; const c = cuesOf('studyBScreens', o), t = o.t, bx = box || FRAME, ink = C_(o.ink, 'ink'), lw = o.lw != null ? o.lw : LW;
    const z = driftZ(o, t, c.turn == null ? 0 : c.turn, (c.same == null ? 6.5 : c.same) + 2), piv = { x: 960, y: 540 }, M = mapper(bx, z, piv);
    const deskY = 800, XS = [500, 1290], loose = o.loose == null ? 1 : o.loose, A = { screens: [], buttons: [] };
    if (!at(t, c.in)) return A;
    BDR.within(g, bx, () => {
      if (o.bg !== false) { g.fillStyle = C_(o.bg, 'cream'); g.fillRect(0, 0, W, H); }
      g.save(); scaleAbout(g, piv.x, piv.y, z); g.lineCap = 'round'; g.lineJoin = 'round';
      g.strokeStyle = ink; g.lineWidth = lw; seg(g, 150, deskY, 1770, deskY);
      XS.forEach((x, i) => {
        const lag = i, dT = since(t, c.turn) - lag, dB = since(t, c.back) - lag;
        let turn = 0;
        if (dB >= 0) turn = dB >= 6 ? 0 : 1 - TURN[dB]; else if (dT >= 0) turn = TURN[Math.min(5, dT)];
        const dc = since(t, c.cable), wob = i === loose && dc >= 0 && dc < 4 ? [1, -0.7, 0.4, 0][dc] : 0;
        const s = labScreen(g, x, 505, 520, 360, { turn, cable: i === loose ? 'loose' : 'in', wob, square: o.colour || 'burnt', squareSize: 180, k: pop(t, c.same, [1.08, 0.97]), standTo: deskY, ink, lw });
        if (s.back && wob && dc < 2) { g.save(); g.strokeStyle = ink; g.lineWidth = lw; seg(g, s.plug.x + 44, s.plug.y - 34, s.plug.x + 58, s.plug.y - 52); seg(g, s.plug.x + 66, s.plug.y - 18, s.plug.x + 88, s.plug.y - 26); g.restore(); }
        A.screens.push(s);
        A.buttons.push(labButton(g, x + 345, deskY, 0.95, { ink, lw, colour: o.buttonColour, shade: o.buttonShade }));
      });
      g.restore();
    });
    return { desk: M.pt({ x: 0, y: deskY }).y, screens: A.screens.map(s => ({ rect: M.rect(s.rect), centre: M.pt(s.centre), plug: M.pt(s.plug), back: s.back })), buttons: A.buttons.map(b => ({ top: M.pt(b.top), base: M.rect(b.base) })), loose };
  }

  // ------------------------------------------------------------------ rows 19-21: the board
  CUES.studyB = { source: 0.17, names: [0.4, 1.6, 2.8, 3.8, 4.9], year: 7.0, journal: 7.7, settle: 8.6,
    squares: 9.6, learn: 11.2, follow: 12.6, rows: 13.6,
    stop: 15.5, button: 20.0, trials: [20.8, 23.4, 25.0], noButton: 22.8,
    remove: 26.5, test: 28.2, bubbleA: 31.5, bubbleB: 34.5, fold: 38.5 };
  BUILD.studyB = ['source: card B wipes in large (cardBig 1.3) and empty; names[5]: each surname lands on its word with a reading mark; year, journal; settle: the card eases to its normal size at (96, 54).',
    'squares: four squares light one after another (slate, moss, plum, burnt). learn: an outcome lands under each: a shock under those in opts.shocks (default plum and burnt), a dashed empty slot under the others.',
    'follow: the others go; the burnt square and its shock travel to the top row (5 drawings) and its screen, slot and desk line draw. rows: the pair repeats into the lower row (4 drawings); a small group of pictogram people stands by each row.',
    'stop: the shocks leave both slots, quietly (3 drawings). The slots stay, dashed and empty, from here on: neither row gets a shock.',
    'button: the top row gets the button and a finger over it. noButton: the lower row gets a dashed place where a button would be.',
    'trials[]: each trial the square comes on in both rows (10 drawings); in the top row the finger presses (drawings 4-7); the square goes; the empty slots pulse (drawings 11-12).',
    'remove: the top row\'s button and finger lift away (2 drawings); both rows now show the dashed place. test: the square lights in both rows and HOLDS through the question.',
    'bubbleA: the top group\'s thought: square, then a shock (the mark keeps a small pulse). bubbleB: the lower group\'s: square, then an empty slot.',
    'fold (needs opts.target, the phone\'s delete button rect in output px; or drive opts.fold 0-1 yourself): the top row\'s square folds in half twice and lands exactly on the target (10 drawings). opts.clear 0-1 fades the rest of the board.'];
  const BL = { rows: [400, 740], floor: 100, mon: { x: 290, dy: -30, w: 270, h: 170 }, sq: 100, slot: { x: 588, dy: -30, size: 108 }, btn: { x: 830, s: 0.85 },
    ppl: { x: 1085, h: 196 }, bub: { x: 1500, dy: -48, w: 460, h: 230 }, learn: { xs: [600, 840, 1080, 1320], y: 400, size: 170, slotY: 590, slot: 104 } };
  function studyB(g, box, o) {
    o = o || {}; const c = cuesOf('studyB', o), t = o.t, bx = box || FRAME, ink = C_(o.ink, 'ink'), lw = o.lw != null ? o.lw : LW;
    const z = driftZ(o, t, c.squares == null ? 9 : c.squares, c.fold == null ? 38 : c.fold), piv = { x: 960, y: 570 }, M = mapper(bx, z, piv);
    const follow = o.follow || 'burnt', shocks = o.shocks || ['plum', 'burnt'], fi = SQ_ORDER.indexOf(follow), trials = (c.trials || []).filter(v => v != null);
    const tg = o.target && o.target.rot != null ? { x: o.target.x - o.target.w / 2, y: o.target.y - o.target.h / 2, w: o.target.w, h: o.target.h } : o.target;   // Machine's rects (they carry rot) are by their centre
    const tgt = tg ? M.inv(tg) : null;
    const foldU = o.fold != null ? clamp(o.fold, 0, 1) : (tgt && at(t, c.fold) ? Math.min(1, (since(t, c.fold) + 1) / 10) : 0);
    const clear = clamp(o.clear || 0, 0, 1), bg = C_(o.bg, 'cream');
    const A = { rows: [{}, {}], learn: [] };
    const sqAt = r => ({ x: BL.mon.x, y: BL.rows[r] + BL.mon.dy }), slAt = r => ({ x: BL.slot.x, y: BL.rows[r] + BL.slot.dy });
    // is the square on its screen now?
    const lightNow = () => {
      if (at(t, c.test)) return { lit: 1, d: since(t, c.test) };
      let last = null; for (const tr of trials) if (at(t, tr)) last = tr;
      if (last != null) { const d = since(t, last); return { lit: d < 10 ? 1 : 0, d, trial: d }; }
      if (at(t, c.remove)) return { lit: 0, d: 99 };
      if (trials.length && t != null && D(trials[0]) - D(t) <= 3) return { lit: 0, d: 99 };
      return { lit: 1, d: 99 };
    };
    BDR.within(g, bx, () => {
      if (o.bg !== false) { g.fillStyle = bg; g.fillRect(0, 0, W, H); }
      g.save(); scaleAbout(g, piv.x, piv.y, z); g.lineCap = 'round'; g.lineJoin = 'round';
      g.save(); g.globalAlpha *= 1 - clear;
      const dF = since(t, c.follow), dR = since(t, c.rows), L = BL.learn;
      // ---- the squares people learned (until one is followed)
      if (at(t, c.squares)) SQ_ORDER.forEach((name, i) => {
        const dl = since(t, c.squares) - i * 3, isF = i === fi;
        if (dl < 0) { A.learn[i] = labSquare(g, L.xs[i], L.y, L.size, { colour: name, lit: 0, lw }); return; }
        const fade = dF < 0 ? 1 : isF ? 1 : [0.6, 0.3, 0][Math.min(2, dF)];
        const shock = shocks.indexOf(name) >= 0, dO = since(t, c.learn) - i * 2;
        if (isF && dF >= 0) return;   // it has left for the top row (drawn below, on its way)
        if (fade <= 0) return;
        g.save(); g.globalAlpha *= fade;
        A.learn[i] = labSquare(g, L.xs[i], L.y, L.size, { colour: name, k: pop(t, c.squares + i * 3 / 12), rays: dl < 2 ? dl + 1 : 0, ink, lw });
        if (dO >= 0) { thenDown(g, L.xs[i], L.y + L.size / 2 + 14, L.slotY - L.slot / 2 - 14, ink, lw); outcomeSlot(g, L.xs[i], L.slotY, L.slot, { mark: shock ? 'shock' : null, markK: dO < 2 ? [1.25, 0.95][dO] : 1, ink, lw }); }
        g.restore();
      });
      // ---- the two rows
      const light = lightNow();
      [0, 1].forEach(r => {
        const y0 = BL.rows[r], fy = y0 + BL.floor, here = r === 0 ? dF >= 5 : dR >= 4, R = A.rows[r];
        if (!here) return;
        const since0 = r === 0 ? dF - 5 : dR - 4;
        g.strokeStyle = ink; g.lineWidth = lw; seg(g, 140, fy, 935, fy);
        const sq = sqAt(r), sl = slAt(r), gone = r === 0 && foldU > 0;
        const m = labScreen(g, sq.x, sq.y, BL.mon.w, BL.mon.h, { square: gone ? null : follow, squareSize: BL.sq, lit: light.lit, k: light.d < 2 ? [1.12, 0.97][light.d] : 1, rays: light.lit && light.d < 2 ? light.d + 1 : 0, standTo: fy, ink, lw });
        R.screen = m.rect; R.square = { x: sq.x - BL.sq / 2, y: sq.y - BL.sq / 2, w: BL.sq, h: BL.sq };
        thenMark(g, sq.x + BL.mon.w / 2 + 16, sl.x - BL.slot.size / 2 - 14, sl.y, { ink, lw });
        // the slot: the shock it learned to expect, until the researchers stop giving it
        const dS = since(t, c.stop), markA = dS < 0 ? 1 : [0.66, 0.33, 0][Math.min(2, dS)];
        const pulse = light.trial != null && light.trial >= 11 && light.trial < 13 ? [1.12, 1.05][light.trial - 11] : 1;
        R.slot = outcomeSlot(g, sl.x, sl.y, BL.slot.size, { mark: markA > 0 ? 'shock' : null, markAlpha: markA, k: pulse, ink, lw });
        // the button (top row), or the place where one would be
        const bxp = BL.btn.x, dRm = since(t, c.remove);
        if (r === 0) {
          if (at(t, c.button) && dRm < 2) {
            const lift = dRm < 0 ? 0 : [26, 64][dRm], al = dRm < 0 ? 1 : [0.7, 0.35][dRm], tr = light.trial, press = tr != null && tr >= 4 && tr < 8 ? 1 : 0;
            if (dRm >= 0) labButton(g, bxp, fy, BL.btn.s, { ghost: true, lw });
            const b = labButton(g, bxp, fy - lift, BL.btn.s * pop(t, c.button), { press, alpha: al, ink, lw, colour: o.buttonColour, shade: o.buttonShade });
            R.button = b;
            if (since(t, c.button) >= 2) {
              const hov = tr != null && tr === 3 ? 18 : tr != null && tr >= 4 && tr < 8 ? 0 : 44;
              labFinger(g, b.top.x, (press ? b.top.y : b.rest.y - lift) - hov, 0.8, { rot: 0.42, alpha: al, halo: bg }); R.finger = { x: b.top.x, y: (press ? b.top.y : b.rest.y - lift) - hov };
            }
          } else if (dRm >= 2) R.button = labButton(g, bxp, fy, BL.btn.s, { ghost: true, lw });
        } else if (at(t, c.noButton) || dRm >= 0) R.button = labButton(g, bxp, fy, BL.btn.s * pop(t, c.noButton, [1.08, 0.98]), { ghost: true, lw });
        // the group: three pictogram people (no count is meant)
        if (since0 >= 1) {
          const px = BL.ppl.x, ph = BL.ppl.h, hop = since0 < 3 ? [-14, -6][since0 - 1] || 0 : 0;
          person(g, px - 60, fy - 4 + hop, ph * 0.84, { fill: TOK.forest }); person(g, px + 60, fy - 4 + hop, ph * 0.84, { fill: TOK.forest });
          const p = person(g, px, fy + hop, ph, { fill: TOK.forest, halo: bg, haloW: 7 });
          R.person = { x: px, y: fy }; R.head = { x: p.head.x, y: p.head.y };
        }
        // what they expect at the test
        const cb = r === 0 ? c.bubbleA : c.bubbleB;
        if (at(t, cb) && R.head) {
          const db = since(t, cb), B = { x: BL.bub.x, y: y0 + BL.bub.dy }, k = db < 2 ? [0.55, 1.06][db] : 1;
          thoughtBubble(g, B.x, B.y, BL.bub.w, BL.bub.h, { to: { x: R.head.x + 44, y: R.head.y - 26 }, k, ink, lw, puffs: db + 1 });
          g.save(); scaleAbout(g, B.x, B.y, k);
          labSquare(g, B.x - 106, B.y, 82, { colour: follow, ink, lw }); thenMark(g, B.x - 48, B.x + 34, B.y, { ink, lw });
          if (r === 0) shockMark(g, B.x + 100, B.y, 1.12, { ink, lw, k: db >= 2 && (Math.floor(db / 4) % 2) ? 1.1 : 1 });
          else outcomeSlot(g, B.x + 100, B.y, 82, { lw });
          g.restore();
          R.bubble = { x: B.x - BL.bub.w / 2, y: B.y - BL.bub.h / 2, w: BL.bub.w, h: BL.bub.h };
        }
      });
      if (A.rows[0].screen && A.rows[1].screen) { g.fillStyle = TOK.forest; g.globalAlpha *= 0.3; g.fillRect(140, 570, 1640, 3); }
      g.restore();   // (end of what opts.clear fades)
      // ---- movers: the followed square and its shock on their way to the top row, then repeating into the lower row
      g.save(); g.globalAlpha *= 1 - clear;
      if (dF >= 0 && dF < 5) {
        const u = ease((dF + 1) / 5), a = { x: L.xs[fi], y: L.y }, b = sqAt(0), sa = { x: L.xs[fi], y: L.slotY }, sb = slAt(0);
        labSquare(g, lerp(a.x, b.x, u), lerp(a.y, b.y, u), lerp(L.size, BL.sq, u), { colour: follow, ink, lw });
        if (shocks.indexOf(follow) >= 0 && at(t, c.learn)) shockMark(g, lerp(sa.x, sb.x, u), lerp(sa.y, sb.y, u), lerp(L.slot, BL.slot.size, u) / 112, { ink, lw });
      }
      if (dR >= 0 && dR < 4) {
        const u = ease((dR + 1) / 4), a = sqAt(0), b = sqAt(1), sa = slAt(0), sb = slAt(1);
        labSquare(g, lerp(a.x, b.x, u), lerp(a.y, b.y, u), BL.sq, { colour: follow, ink, lw });
        shockMark(g, lerp(sa.x, sb.x, u), lerp(sa.y, sb.y, u), BL.slot.size / 112, { ink, lw });
      }
      g.restore();
      // ---- the fold into the phone's delete button
      if (foldU > 0 && tgt) A.fold = foldSquare(g, A.rows[0].square || { x: BL.mon.x - BL.sq / 2, y: BL.rows[0] + BL.mon.dy - BL.sq / 2, w: BL.sq, h: BL.sq }, tgt, foldU, { colour: follow, ink, lw: lw / z, r: o.targetR != null ? o.targetR / M.k : null });
      g.restore();
      // ---- source card B, outside the drift: large while the five names are read, then its normal size
      if (o.source !== false && at(t, c.source)) {
        const big = o.cardBig || 1.3, small = o.cardScale || 1, s = at(t, c.settle) ? lerp(big, small, prog(t, c.settle, 3)) : big;
        const rv = (c.names || []).concat([c.year, c.journal]).map(v => v == null ? null : v - c.source);
        g.save(); g.globalAlpha *= 1 - clear;
        A.source = sourceCard(g, 'B', 96, 54, { t: t == null ? null : t - c.source, scale: s, reveal: t == null ? null : rv, pulse: o.sourcePulse });
        g.restore();
      }
    });
    const rowOut = R => ({ screen: M.rect(R.screen), square: M.rect(R.square), slot: M.rect(R.slot), button: R.button ? { top: M.pt(R.button.top), base: M.rect(R.button.base) } : null, finger: M.pt(R.finger), person: M.pt(R.person), head: M.pt(R.head), bubble: M.rect(R.bubble) });
    return { rows: A.rows.map(rowOut), learn: A.learn.map(r => M.rect(r)), fold: foldU, foldRect: A.fold ? M.rect(A.fold) : null, source: A.source ? M.fixed.rect(A.source) : null,
      square: M.rect({ x: BL.mon.x - BL.sq / 2, y: BL.rows[0] + BL.mon.dy - BL.sq / 2, w: BL.sq, h: BL.sq }) };
  }
  function thenDown(g, x, y0, y1, ink, lw) { g.save(); g.lineCap = 'round'; g.lineJoin = 'round'; g.strokeStyle = ink; g.lineWidth = lw * 1.15; g.beginPath(); g.moveTo(x, y0); g.lineTo(x, y1); g.moveTo(x - 10, y1 - 10); g.lineTo(x, y1); g.lineTo(x + 10, y1 - 10); g.stroke(); g.restore(); }

  // ================================================================== STUDY A (Hackmann, Clark & McManus 2000; row 9)
  // An interview study of 22 patients. It shows a link, not a cause: the tie to a memory is a plain line with two
  // ends, never an arrow, and `most` stays a word (no share of the cards is ever marked).
  // who each of the 22 is: [hair, tone (0 ink, 1 soft), glasses]. No two share hair and tone, and the second row is
  // not the first row again; height, build, head and collar come from a seeded hash of the index
  const A_WHO = [['bob', 0, 0], ['curls', 1, 0], ['sides', 0, 0], ['bun', 1, 0], ['tail', 0, 0], ['none', 0, 0], ['long', 0, 1], ['fringe', 1, 0], ['crop', 0, 1], ['part', 1, 0], ['tuft', 0, 0],
    ['part', 0, 0], ['none', 0, 1], ['crop', 1, 0], ['long', 1, 0], ['tuft', 0, 1], ['bob', 1, 0], ['sides', 1, 1], ['bun', 0, 0], ['curls', 0, 0], ['fringe', 0, 0], ['tail', 1, 0]];
  function whoOf(i) {
    const r = n => hash(i * 13 + 5, n * 7 + 1), w = A_WHO[i];
    return { hair: w[0], tone: w[1], glasses: !!w[2], tall: 0.84 + 0.16 * r(1), build: 0.42 + 0.1 * r(2), head: 0.96 + 0.12 * r(3), wide: 0.9 + 0.12 * r(4),
      round: 0.55 + 0.4 * r(5), collar: Math.floor(r(7) * 4), lean: (r(8) - 0.5) * 0.034 };
  }
  // one of the 22: an individual outline (feet at x, y; h = the tallest of them). i 0-21 picks who; k = a pop
  function outline(g, x, y, h, i, o) {
    o = o || {}; const who = whoOf((((i | 0) % 22) + 22) % 22), ink = C_(o.ink, 'ink'), lw = o.lw != null ? o.lw : LW, k = o.k || 1, fill = C_(o.fill, 'paper');
    const hh = h * who.tall, hr = hh * 0.15 * who.head, bw = hh * who.build, top = -(hh - hr * 2 - hh * 0.03), cr = bw / 2 * who.round, hy = -hh + hr, hx = hr * who.wide;
    const tone = who.tone ? TOK.soft : ink, hair = who.hair;
    g.save(); g.translate(x, y); g.scale(k, k); g.rotate(who.lean); g.lineJoin = 'round'; g.lineCap = 'round'; g.lineWidth = lw / k; g.strokeStyle = ink;
    if (o.alpha != null) g.globalAlpha *= o.alpha;
    const dot = (cx, cy, r, f) => { g.beginPath(); g.arc(cx, cy, r, 0, TAU); g.fillStyle = f; g.fill(); g.stroke(); };
    // hair that falls behind the head
    if (hair === 'long') { rr(g, -hx * 1.2, hy - hr * 1.12, hx * 2.4, hr * 3.0, hr * 1.05); g.fillStyle = tone; g.fill(); g.stroke(); }
    if (hair === 'bob') { rr(g, -hx * 1.24, hy - hr * 1.16, hx * 2.48, hr * 2.2, hr * 0.95); g.fillStyle = tone; g.fill(); g.stroke(); }
    if (hair === 'tail') { g.beginPath(); g.ellipse(hx * 1.12, hy + hr * 0.25, hr * 0.34, hr * 0.85, -0.28, 0, TAU); g.fillStyle = tone; g.fill(); g.stroke(); }
    if (hair === 'bun') dot(0, hy - hr * 1.18, hr * 0.42, tone);
    // the body: a rounded-shouldered shape, and what it wears at the neck
    g.beginPath(); g.moveTo(-bw / 2, 0); g.lineTo(-bw / 2, top + cr); g.quadraticCurveTo(-bw / 2, top, -bw / 2 + cr, top); g.lineTo(bw / 2 - cr, top); g.quadraticCurveTo(bw / 2, top, bw / 2, top + cr); g.lineTo(bw / 2, 0); g.closePath();
    g.fillStyle = fill; g.fill(); g.stroke();
    if (h >= 120) {
      g.save(); g.lineWidth = lw * 0.8 / k;
      if (who.collar === 1) { g.beginPath(); g.moveTo(-bw * 0.15, top); g.lineTo(0, top + bw * 0.24); g.lineTo(bw * 0.15, top); g.stroke(); }
      else if (who.collar === 2) { g.beginPath(); g.arc(0, top, bw * 0.17, 0.12, Math.PI - 0.12); g.stroke(); }
      else if (who.collar === 3) { seg(g, 0, top + bw * 0.06, 0, -hh * 0.2); for (let b = 0; b < 3; b++) { g.beginPath(); g.arc(bw * 0.07, top + bw * (0.2 + b * 0.22), 2.2, 0, TAU); g.fillStyle = ink; g.fill(); } }
      g.restore();
    }
    // the head, and the hair on it
    const head = () => { g.beginPath(); g.ellipse(0, hy, hx, hr, 0, 0, TAU); };
    head(); g.fillStyle = fill; g.fill();
    g.save(); head(); g.clip(); g.fillStyle = tone;
    const cap = f => g.fillRect(-hx * 1.2, hy - hr * 1.1, hx * 2.4, hr * (0.1 + f));
    if (hair === 'crop') cap(0.6); if (hair === 'bun' || hair === 'tail') cap(0.5); if (hair === 'bob') cap(0.45); if (hair === 'fringe') cap(0.78);
    if (hair === 'part') { g.beginPath(); g.arc(-hx * 0.45, hy - hr * 0.95, hr * 1.02, 0, TAU); g.fill(); }
    if (hair === 'long') { g.beginPath(); g.arc(-hx * 0.8, hy - hr * 0.8, hr * 0.86, 0, TAU); g.arc(hx * 0.8, hy - hr * 0.8, hr * 0.86, 0, TAU); g.fill(); }
    if (hair === 'sides') { g.beginPath(); g.arc(-hx * 1.02, hy - hr * 0.1, hr * 0.5, 0, TAU); g.arc(hx * 1.02, hy - hr * 0.1, hr * 0.5, 0, TAU); g.fill(); }
    g.restore();
    head(); g.stroke();
    if (hair === 'curls') for (let c = 0; c < 5; c++) { const a = Math.PI * (1.08 + c * 0.21); dot(Math.cos(a) * hx * 0.92, hy + Math.sin(a) * hr * 0.92, hr * 0.36, tone); }
    if (hair === 'tuft') for (let c = -1; c <= 1; c++) seg(g, c * hr * 0.22, hy - hr * 0.98, c * hr * 0.42, hy - hr * 1.36);
    if (who.glasses && h >= 120) { g.save(); g.lineWidth = lw * 0.8 / k; g.beginPath(); g.arc(-hx * 0.4, hy + hr * 0.08, hr * 0.27, 0, TAU); g.moveTo(hx * 0.4 + hr * 0.27, hy + hr * 0.08); g.arc(hx * 0.4, hy + hr * 0.08, hr * 0.27, 0, TAU); g.moveTo(-hx * 0.4 + hr * 0.27, hy + hr * 0.08); g.lineTo(hx * 0.4 - hr * 0.27, hy + hr * 0.08); g.stroke(); g.restore(); }
    g.restore();
    return { head: { x, y: y + hy * k, r: hr * k }, top: y - hh * k, chest: { x, y: y + (top * 0.52) * k }, w: bw * k, h: hh * k, rect: { x: x - bw * k / 2, y: y - hh * k, w: bw * k, h: hh * k } };
  }
  // a pencil line: the points joined smoothly, drawn twice a hair apart. Seeded: the drawing is the same on every frame.
  function pencil(g, pts, seed, j) {
    j = j == null ? 1.8 : j; const a0 = g.globalAlpha;
    for (let p = 0; p < 2; p++) {
      const P = pts.map((q, i) => [q[0] + (hash(seed * 31 + p, i * 2) - 0.5) * 2 * j, q[1] + (hash(seed * 31 + p, i * 2 + 1) - 0.5) * 2 * j]);
      g.beginPath(); g.moveTo(P[0][0], P[0][1]);
      if (P.length === 2) g.lineTo(P[1][0], P[1][1]);
      else { for (let i = 1; i < P.length - 1; i++) g.quadraticCurveTo(P[i][0], P[i][1], (P[i][0] + P[i + 1][0]) / 2, (P[i][1] + P[i + 1][1]) / 2); g.lineTo(P[P.length - 1][0], P[P.length - 1][1]); }
      g.globalAlpha = a0 * (p ? 0.5 : 1); g.stroke();
    }
    g.globalAlpha = a0;
  }
  // The pencilled self-portrait card: 300 x 380 at s = 1, origin its centre. One drawing, never redrawn: the same
  // lines on every frame and over every room. deck = n more cards showing behind it (a pile, not a count).
  function selfPortrait(g, x, y, s, o) {
    o = o || {};
    return prop(g, x, y, s, o, (lw, ink) => {
      if (o.alpha != null) g.globalAlpha *= o.alpha;
      const deck = o.deck || 0;
      for (let d = deck; d >= 1; d--) { rr(g, -150 + d * 7, -190 + d * 6, 300, 380, 10); paint(g, d % 2 ? TOK.line : TOK.paper); }
      rr(g, -150, -190, 300, 380, 10); paint(g, C_(o.paper, 'paper'));
      g.save(); rr(g, -148, -188, 296, 376, 9); g.clip();
      g.strokeStyle = C_(o.pencil, 'soft'); g.lineWidth = 2.6; g.lineCap = 'round'; g.lineJoin = 'round';
      const cx = 4, cy = -50, rx = 60, ry = 74, oval = []; for (let a = -100; a <= 290; a += 30) oval.push([cx + rx * Math.cos(a * DEG), cy + ry * Math.sin(a * DEG)]);
      pencil(g, oval, 1, 2.2);
      const hairPts = []; for (let i = 0; i <= 13; i++) { const hx = -52 + i * 8.6, u = clamp((hx - cx) / (rx + 2), -1, 1), yt = cy - (ry + 7) * Math.sqrt(1 - u * u); hairPts.push([hx, i % 2 ? yt + 15 + (i % 3) * 5 : yt]); }
      pencil(g, hairPts, 2, 2.4);
      pencil(g, [[-58, -58], [-52, -112], [-6, -134], [48, -118], [66, -62]], 3, 2);
      pencil(g, [[-38, -64], [-24, -71], [-11, -76]], 4, 1.2); pencil(g, [[15, -76], [28, -71], [41, -64]], 5, 1.2);      // brows: the inner ends raised
      pencil(g, [[-33, -53], [-22, -47], [-11, -52]], 6, 1); pencil(g, [[15, -52], [26, -47], [36, -53]], 7, 1);          // eyes: lowered
      pencil(g, [[4, -44], [-2, -26], [7, -22]], 8, 1); pencil(g, [[-13, -3], [1, -7], [17, -2]], 9, 1);                   // nose, a small tight mouth
      for (let i = 0; i < 4; i++) { pencil(g, [[-46 + i * 6, -30], [-39 + i * 6, -19]], 10 + i, 0.8); pencil(g, [[30 + i * 6, -30], [37 + i * 6, -19]], 20 + i, 0.8); }   // the cheeks, hatched
      pencil(g, [[-20, 18], [-22, 40], [-28, 60]], 30, 1.4); pencil(g, [[27, 18], [29, 40], [35, 60]], 31, 1.4);
      pencil(g, [[-28, 60], [-82, 70], [-114, 102], [-122, 196]], 32, 2); pencil(g, [[35, 60], [86, 70], [118, 102], [126, 196]], 33, 2);   // shoulders, drawn up
      pencil(g, [[-28, 60], [3, 88], [35, 60]], 34, 1.4);
      g.lineWidth = 2; for (let i = 0; i < 5; i++) pencil(g, [[92 + i * 11, -112 + i * 5], [78 + i * 11, -80 + i * 5]], 40 + i, 1.2);     // a shadow beside the head
      for (let i = 0; i < 6; i++) pencil(g, [[-140 + i * 9, 150 - i * 3], [-128 + i * 9, 122 - i * 3]], 50 + i, 1.2);
      g.restore();
      return { rect: { x: -150, y: -190, w: 300, h: 380 }, centre: { x: 0, y: 0 }, left: { x: -150, y: 0 }, right: { x: 150 + deck * 7, y: 0 }, top: { x: 0, y: -190 }, bottom: { x: 0, y: 190 } };
    });
  }
  // a small image card, one for each of the 22 (centre x, y): paper and a few pencil marks, each a little different
  function imageCard(g, x, y, w, i, o) {
    o = o || {}; const h = w * 1.27, k = o.k || 1;
    g.save(); g.translate(x, y); g.scale(k, k); g.rotate((hash(i, 91) - 0.5) * 0.16); g.lineJoin = 'round'; g.lineCap = 'round';
    if (o.alpha != null) g.globalAlpha *= o.alpha;
    g.lineWidth = (o.lw != null ? o.lw : LW) * 0.85 / k; g.strokeStyle = C_(o.ink, 'ink'); rr(g, -w / 2, -h / 2, w, h, w * 0.08); g.fillStyle = TOK.paper; g.fill(); g.stroke();
    if (w >= 22) {
      g.strokeStyle = TOK.soft; g.lineWidth = Math.max(1.4, w * 0.045); const u = w / 44, v = i % 4;
      g.beginPath(); g.ellipse(0, -h * 0.12, (7 + (i % 3)) * u, (9 + (i % 2) * 2) * u, 0, 0.3, TAU); g.stroke();
      g.beginPath(); g.moveTo(-13 * u, h * 0.36); g.quadraticCurveTo(-11 * u, h * 0.14, 0, h * 0.13); g.quadraticCurveTo(11 * u, h * 0.14, 13 * u, h * 0.36); g.stroke();
      if (v === 1) { seg(g, 9 * u, -h * 0.34, 15 * u, -h * 0.26); seg(g, 12 * u, -h * 0.38, 18 * u, -h * 0.3); }
      if (v === 2) { seg(g, -17 * u, -h * 0.02, -12 * u, h * 0.06); seg(g, -17 * u, h * 0.06, -12 * u, h * 0.14); }
      if (v === 3) { g.beginPath(); g.arc(13 * u, -h * 0.3, 3.4 * u, 0, TAU); g.stroke(); }
    }
    g.restore();
    return { x: x - w * k / 2, y: y - h * k / 2, w: w * k, h: h * k };
  }
  // a plain room (0 moss: a hallway, 1 plum: a table, 2 night: rows of seats): flat shapes in one colour family, no
  // detail that could be read as a place. The middle is left for the card.
  function plainRoom(g, R, n, o) {
    o = o || {}; const fam = [[TOK.moss, TOK.mossDeep, TOK.mossPale], [TOK.plum, TOK.plumDeep, TOK.plumPale], [TOK.night, TOK.nightDeep, TOK.nightLit]][((n % 3) + 3) % 3];
    const X = u => R.x + R.w * u, Y = v => R.y + R.h * v, ph = R.h * 0.5;
    // the people in it: flat shapes in the floor's colour, standing up out of the floor (cut at the floor line)
    const folk = list => { g.save(); g.beginPath(); g.rect(R.x, R.y, R.w, R.h * 0.76 + 1); g.clip(); list.forEach(([u, v, k2]) => person(g, X(u), Y(v), ph * k2, { fill: fam[1], halo: fam[0], haloW: 5 })); g.restore(); };
    g.save(); g.lineJoin = 'round'; rr(g, R.x, R.y, R.w, R.h, 16); g.save(); g.clip();
    g.fillStyle = fam[0]; g.fillRect(R.x, R.y, R.w, R.h); g.fillStyle = fam[1]; g.fillRect(R.x, Y(0.76), R.w, R.h * 0.24 + 1);
    n = ((n % 3) + 3) % 3;
    if (n === 0) {
      g.fillStyle = fam[2]; g.fillRect(X(0.07), Y(0.2), R.w * 0.12, R.h * 0.56); g.fillStyle = fam[1]; g.beginPath(); g.arc(X(0.17), Y(0.5), 6, 0, TAU); g.fill();
      g.fillRect(X(0.74), Y(0.16), R.w * 0.18, 8); g.fillRect(X(0.74), Y(0.16), 8, R.h * 0.2); g.fillRect(X(0.92) - 8, Y(0.16), 8, R.h * 0.2); g.fillRect(X(0.74), Y(0.36) - 8, R.w * 0.18, 8);
      folk([[0.27, 0.93, 0.9], [0.72, 0.93, 0.84], [0.8, 0.93, 0.94], [0.89, 0.93, 0.86]]);
    } else if (n === 1) {
      g.fillStyle = fam[1]; g.fillRect(X(0.5) - 3, R.y, 6, R.h * 0.1); g.fillStyle = fam[2]; g.beginPath(); g.moveTo(X(0.5) - 70, Y(0.17)); g.lineTo(X(0.5) - 34, Y(0.1)); g.lineTo(X(0.5) + 34, Y(0.1)); g.lineTo(X(0.5) + 70, Y(0.17)); g.closePath(); g.fill();
      folk([[0.12, 0.82, 0.92], [0.25, 0.82, 1], [0.75, 0.82, 0.92], [0.88, 0.82, 1]]);
      g.fillStyle = fam[2]; g.fillRect(X(0.04), Y(0.62), R.w * 0.92, R.h * 0.075); g.fillStyle = fam[1]; g.fillRect(X(0.08), Y(0.695), 16, R.h * 0.07); g.fillRect(X(0.92) - 16, Y(0.695), 16, R.h * 0.07);
    } else {
      g.fillStyle = fam[2]; g.fillRect(X(0.72), Y(0.12), R.w * 0.2, R.h * 0.34); g.fillStyle = fam[0]; g.fillRect(X(0.82) - 4, Y(0.12), 8, R.h * 0.34); g.fillRect(X(0.72), Y(0.29) - 4, R.w * 0.2, 8);
      const rowOf = []; for (let j = 0; j < 10; j++) rowOf.push([0.07 + j * 0.096, 1.1, 0.86 + 0.1 * hash(j, 3)]); folk(rowOf);
    }
    g.restore(); rr(g, R.x, R.y, R.w, R.h, 16); g.strokeStyle = C_(o.ink, 'ink'); g.lineWidth = o.lw != null ? o.lw : LW; g.stroke(); g.restore();
    return R;
  }
  // a tie between two things: a plain line with a small round end at each side. It has no head: a link, not a cause.
  function tie(g, a, b, k, o) {
    o = o || {}; k = k == null ? 1 : k; if (k <= 0) return;
    const e = { x: lerp(a.x, b.x, k), y: lerp(a.y, b.y, k) };
    g.save(); g.lineCap = 'round'; g.strokeStyle = C_(o.ink, 'ink'); g.fillStyle = C_(o.ink, 'ink'); g.lineWidth = (o.lw != null ? o.lw : LW) * 1.3;
    seg(g, a.x, a.y, e.x, e.y); g.beginPath(); g.arc(a.x, a.y, 8, 0, TAU); g.fill(); if (k >= 1) { g.beginPath(); g.arc(b.x, b.y, 8, 0, TAU); g.fill(); }
    g.restore();
  }
  // a memory: an older, dashed frame with a plain encounter in it (one small outline, others standing over it)
  function memoryFrame(g, R, o) {
    o = o || {}; const k = o.k || 1, cx = R.x + R.w / 2, cy = R.y + R.h / 2, soft = C_(o.soft, 'soft');
    g.save(); scaleAbout(g, cx, cy, k); g.lineJoin = 'round'; g.lineCap = 'round';
    rr(g, R.x, R.y, R.w, R.h, 14); g.fillStyle = TOK.line; g.fill(); g.setLineDash([16, 11]); g.strokeStyle = soft; g.lineWidth = (o.lw != null ? o.lw : LW) / k; g.stroke(); g.setLineDash([]);
    const fy = R.y + R.h * 0.86, ph = R.h * 0.62;
    [[0.5, 1], [0.68, 0.94], [0.84, 1.02]].forEach(([u, kk]) => person(g, R.x + R.w * u, fy, ph * kk, { outline: true, line: soft, lw: 2.4, fill: TOK.line }));
    person(g, R.x + R.w * 0.2, fy, ph * 0.56, { outline: true, line: soft, lw: 2.4, fill: TOK.line });
    g.strokeStyle = soft; g.lineWidth = 2.4; seg(g, R.x + R.w * 0.08, fy, R.x + R.w * 0.92, fy);
    g.restore();
    return R;
  }

  CUES.studyA = { source: 0.17, year: 0.5, names: [1.6, 2.7, 3.6], journal: 4.6, people: 5.2, count: 8.9, all: 9.6, portrait: 11.2, rooms: [12.2, 13.1, 14.0], most: 15.2, link: 16.4, memory: 17.0 };
  BUILD.studyA = ['source: card A wipes in empty; year lands in its place (the narration says it first); names[3]: each surname lands on its word; journal.',
    'people: the 22 arrive one at a time in reading order, two rows of 11, one every opts.every drawings (default 2): a count the eye can follow. Each is a different outline.',
    'count: the numeral 22 lands at the end of the second row when the last one has (if cues.people is given without cues.count, count follows it).',
    'all: a small image card pops at each chest, one a drawing, in the same order: all 22 described one.',
    'portrait: one card (opts.pick, default the 6th) grows to the middle and is the pencilled self-portrait; the 22 draw down into a strip along the bottom (5 drawings).',
    'rooms[3]: a plain room cuts in behind the card and changes twice (moss hallway, plum table, night seats). The card does not change by one line: the same drawing over every room. HOLD on any of them.',
    'most: the room goes; the card moves left and a pile shows behind it; the word most lands beside it. link: a plain tie draws to the right (no arrowhead). memory: a dashed, older frame pops at its end.'];
  const AL = { cols: 11, x0: 196, dx: 132, rows: [520, 852], h: 232, num: { x: 1714, y: 842, size: 136 }, strip: { x0: 500, dx: 40, y: 932, h: 78, num: { x: 1408, y: 930, size: 56 } },
    room: { x: 330, y: 170, w: 1260, h: 650 }, card: { x: 960, y: 496 }, cardMost: { x: 790, y: 496 }, cardS: 1.2, most: { x: 330, y: 545, size: 132 }, mem: { x: 1290, y: 320, w: 400, h: 352 }, small: 48 };
  function studyA(g, box, o) {
    o = o || {}; const c = cuesOf('studyA', o), t = o.t, bx = box || FRAME, ink = C_(o.ink, 'ink'), lw = o.lw != null ? o.lw : LW, every = Math.max(1, o.every || 2), pick = o.pick == null ? 5 : o.pick;
    if (o.cues && o.cues.people != null && !('count' in o.cues)) c.count = c.people + 22 * every / 12;
    const z = driftZ(o, t, c.people == null ? 5 : c.people, (c.memory == null ? 17 : c.memory) + 3), piv = { x: 960, y: 540 }, M = mapper(bx, z, piv);
    const rooms = (c.rooms || []).filter(v => v != null), A = { people: [] };
    BDR.within(g, bx, () => {
      if (o.bg !== false) { g.fillStyle = C_(o.bg, 'cream'); g.fillRect(0, 0, W, H); }
      g.save(); scaleAbout(g, piv.x, piv.y, z); g.lineCap = 'round'; g.lineJoin = 'round';
      const dP = since(t, c.portrait), toStrip = dP < 0 ? 0 : ease(Math.min(1, (dP + 1) / 5)), dM = since(t, c.most), dA = since(t, c.all);
      // ---- a room behind the card (from the first rooms cue until `most`)
      let roomN = -1; rooms.forEach((r, i) => { if (at(t, r)) roomN = i; });
      if (roomN >= 0 && dM < 2 && o.room !== false) {
        const dr = since(t, rooms[roomN]), k = dM >= 0 ? [0.96, 0.9][dM] : dr < 1 ? 1.015 : 1;
        g.save(); scaleAbout(g, 960, AL.room.y + AL.room.h / 2, k); if (dM >= 0) g.globalAlpha *= [0.6, 0.25][dM];
        A.room = plainRoom(g, AL.room, roomN, { ink, lw }); g.restore();
      }
      // ---- the 22
      const gridAt = i => ({ x: AL.x0 + (i % AL.cols) * AL.dx, y: AL.rows[Math.floor(i / AL.cols)], h: AL.h }), stripAt = i => ({ x: AL.strip.x0 + i * AL.strip.dx, y: AL.strip.y, h: AL.strip.h });
      if (at(t, c.people)) for (let i = 0; i < 22; i++) {
        const d = since(t, c.people) - i * every; if (d < 0) break;
        const a = gridAt(i), b = stripAt(i), P = { x: lerp(a.x, b.x, toStrip), y: lerp(a.y, b.y, toStrip), h: lerp(a.h, b.h, toStrip) };
        const f = outline(g, P.x, P.y, P.h, i, { k: d < 2 ? [1.12, 0.97][d] : 1, ink, lw: lerp(lw, lw * 0.62, toStrip) });
        A.people.push(f.rect);
        const dc = dA - i;
        if (dc >= 0 && !(i === pick && dP >= 0)) imageCard(g, f.chest.x, f.chest.y + P.h * 0.06, AL.small * P.h / AL.h, i, { k: dc < 2 ? [1.2, 0.95][dc] : 1, ink, lw: lerp(lw, lw * 0.6, toStrip) });
      }
      // ---- the count, written once all 22 are there
      if (at(t, c.count)) {
        const n = AL.num, s = AL.strip.num, k = pop(t, c.count, [1.14, 0.96]), size = lerp(n.size, s.size, toStrip), x = lerp(n.x, s.x, toStrip), y = lerp(n.y, s.y, toStrip);
        g.save(); scaleAbout(g, x, y - size * 0.35, k); A.count = type(g, TEXT.count, x, y, { role: 'value', size, colour: ink, align: 'center' }); g.restore();
      }
      // ---- the one card: a pencilled self-portrait, unchanged over every room
      if (dP >= 0) {
        const from = gridAt(pick), fw = whoOf(pick), fc = { x: from.x, y: from.y - from.h * fw.tall * 0.47 }, u = ease(Math.min(1, (dP + 1) / 5));
        const mv = dM < 0 ? 0 : ease(Math.min(1, (dM + 1) / 4)), home = { x: lerp(AL.card.x, AL.cardMost.x, mv), y: lerp(AL.card.y, AL.cardMost.y, mv) };
        const deck = dM >= 2 ? Math.min(5, dM - 1) : 0;
        A.card = selfPortrait(g, lerp(fc.x, home.x, u), lerp(fc.y, home.y, u), lerp(AL.small / 300, AL.cardS, u), { rot: lerp(0, -0.035, u), deck, ink, lw });
      }
      // ---- most of those images were linked to memories: a word, a tie, a memory
      if (at(t, c.most)) {
        const k = pop(t, c.most + 2 / 12, [1.12, 0.97]);
        if (dM >= 2) { g.save(); scaleAbout(g, AL.most.x, AL.most.y - 40, k); A.most = type(g, TEXT.most, AL.most.x, AL.most.y, { role: 'value', size: AL.most.size, colour: ink, align: 'center' }); g.restore(); }
      }
      if (at(t, c.link)) { const a = { x: AL.cardMost.x + (150 + 5 * 7) * AL.cardS + 28, y: AL.cardMost.y }, b = { x: AL.mem.x - 26, y: AL.cardMost.y }; tie(g, a, b, prog(t, c.link, 3), { ink, lw }); A.tie = { a, b }; }
      if (at(t, c.memory)) A.memory = memoryFrame(g, AL.mem, { k: pop(t, c.memory, [1.08, 0.98]), lw });
      g.restore();
      if (o.source !== false && at(t, c.source)) {
        const rv = (c.names || []).concat([c.year, c.journal]).map(v => v == null ? null : v - c.source);
        A.source = sourceCard(g, 'A', 96, 54, { t: t == null ? null : t - c.source, reveal: t == null ? null : rv, pulse: o.sourcePulse, scale: o.cardScale });
      }
    });
    return { people: A.people.map(r => M.rect(r)), count: M.rect(A.count), card: A.card ? { rect: M.rect(A.card.rect), centre: M.pt(A.card.centre), right: M.pt(A.card.right) } : null, room: M.rect(A.room), most: M.rect(A.most),
      tie: A.tie ? { a: M.pt(A.tie.a), b: M.pt(A.tie.b) } : null, memory: M.rect(A.memory), source: A.source ? M.fixed.rect(A.source) : null };
  }

  // ================================================================== BOOKS, THE ENVELOPE AND ITS BOX (rows 8, 12)
  // The two books: spines to us, lying on a base line (lay 'flat', the default) or standing on it (lay 'stand', the
  // words reading down the spine). (x, y) = the left end of the first book ON the base line (the desk top). s = 1: a
  // spine 92 thick and as long as its words in Marcellus at 30 px (so s >= 0.74 keeps them at 22 px).
  // n = 1 | 2 books; u 0-1 = the second sliding into place from the right (0 = not there, 1 = home), beside the first
  // (place 'beside') or on top of it (place 'on'). -> {first, second (its home), secondNow, top, right} rects in output px
  const BOOKS = [{ text: TEXT.freud, cover: TOK.plum, band: TOK.plumDeep }, { text: TEXT.adler, cover: TOK.slate, band: TOK.night }];
  function books(g, x, y, s, o) {
    o = o || {}; const stand = o.lay === 'stand', n = o.n === 1 ? 1 : 2, u = o.u == null ? 1 : clamp(o.u, 0, 1), on = o.place === 'on', Tk = 92, size = 30;
    return prop(g, x, y, s, o, (lw, ink) => {
      const L = BOOKS.map(b => Math.ceil(measure(g, b.text, 'plaque', size)) + 148);
      const spine = (b, len) => {
        rr(g, 0, -Tk, len, Tk, 7); paint(g, b.cover);
        g.fillStyle = b.band; g.fillRect(22, -Tk + lw / 2, 14, Tk - lw); g.fillRect(len - 36, -Tk + lw / 2, 14, Tk - lw);
        g.save(); g.lineWidth = lw * 0.8; seg(g, 22, -Tk, 22, 0); seg(g, 36, -Tk, 36, 0); seg(g, len - 36, -Tk, len - 36, 0); seg(g, len - 22, -Tk, len - 22, 0);
        rr(g, 52, -Tk + 17, len - 104, Tk - 34, 4); g.fillStyle = TOK.paper; g.fill(); g.stroke(); g.restore();
        type(g, b.text, len / 2, -Tk / 2 + size * 0.36, { role: 'plaque', size, colour: TOK.ink, align: 'center' });
      };
      const home = [{ x: 0, y: 0 }, stand ? { x: Tk + 8, y: 0 } : on ? { x: 26, y: -Tk } : { x: L[0] + 16, y: 0 }], slide = (1 - u) * (o.slide == null ? 760 : o.slide);
      const rectOf = (i, dx) => stand ? { x: home[i].x + dx, y: -L[i], w: Tk, h: L[i] } : { x: home[i].x + dx, y: home[i].y - Tk, w: L[i], h: Tk };
      const draw = (i, dx) => { g.save(); if (stand) { g.translate(home[i].x + dx, -L[i]); g.rotate(Math.PI / 2); } else g.translate(home[i].x + dx, home[i].y); spine(BOOKS[i], L[i]); g.restore(); };
      draw(0, 0); if (n === 2 && u > 0) draw(1, slide);
      const A = { first: rectOf(0, 0), second: n === 2 ? rectOf(1, 0) : null, secondNow: n === 2 && u > 0 ? rectOf(1, slide) : null };
      const last = n === 2 ? A.second : A.first; A.top = { x: 0, y: Math.min(A.first.y, last.y) }; A.right = { x: Math.max(A.first.x + A.first.w, last.x + last.w), y: 0 };
      return A;
    });
  }
  // The sealed envelope, marked TAKE 1 (its back: the flap down, a small plum seal). Origin its centre; 320 x 200 at s = 1.
  function envelope(g, x, y, s, o) {
    o = o || {};
    return prop(g, x, y, s, o, (lw, ink) => {
      if (o.alpha != null) g.globalAlpha *= o.alpha;
      rr(g, -160, -100, 320, 200, 8); paint(g, C_(o.paper, 'paper'));
      g.save(); g.lineWidth = lw * 0.85; g.beginPath(); g.moveTo(-158, -96); g.lineTo(0, -6); g.lineTo(158, -96); g.stroke(); g.restore();
      if (o.seal !== false) { g.beginPath(); g.arc(0, -8, 15, 0, TAU); paint(g, TOK.plum); g.save(); g.lineWidth = lw * 0.7; g.beginPath(); g.arc(0, -8, 8, 0, TAU); g.stroke(); g.restore(); }
      // the words: Marcellus, as the look asks. Its figure 1 is drawn like a capital I, so that one figure is set in Lato
      // unless figure: 'marcellus'
      let tb;
      if (o.figure !== 'marcellus') {   // the figure 1 in Lato (D4): Marcellus draws it like a capital I
        const a = TEXT.take.slice(0, -1), b = TEXT.take.slice(-1), wa = measure(g, a, 'plaque', 44), wb = measure(g, b, 'sourceJ', 47), x0 = -(wa + wb) / 2;
        const ra = type(g, a, x0, 66, { role: 'plaque', size: 44, colour: TOK.ink }), rb = type(g, b, x0 + wa, 66, { role: 'sourceJ', size: 47, colour: TOK.ink });
        tb = { x: ra.x, y: ra.y, w: wa + wb, h: ra.h };
      } else tb = type(g, TEXT.take, 0, 66, { role: 'plaque', size: 44, colour: TOK.ink, align: 'center' });
      return { rect: { x: -160, y: -100, w: 320, h: 200 }, centre: { x: 0, y: 0 }, top: { x: 0, y: -100 }, bottom: { x: 0, y: 100 }, words: tb };
    });
  }
  // The box it drops into: a small box with a lid and a latch, seen a little from above. Origin = the middle of its
  // base; 420 x 230 (shut) at s = 1. open 0-1 = the lid (1 = standing open); latch 0-1 (1 = down over its staple);
  // layer 'back' (the inside, and the lid while it stands open) | 'front' (the front, the shut lid, the latch) | 'all':
  // draw back, then what falls in, then front. Night colours and a cream line by default (it belongs to tonight's room).
  function latchBox(g, x, y, s, o) {
    o = o || {}; const open = clamp(o.open == null ? 0 : o.open, 0, 1), latch = clamp(o.latch == null ? (open > 0 ? 0 : 1) : o.latch, 0, 1), layer = o.layer || 'all';
    return prop(g, x, y, s, Object.assign({}, o, { ink: C_(o.ink, 'line') }), (lw, ink) => {
      const col = C_(o.colour, 'nightLit'), inside = C_(o.inside, 'nightDeep'), lidCol = C_(o.lid, 'slate'), metal = C_(o.metal, 'slatePale');
      const ey = lerp(-230, -430, open), ew = lerp(210, 186, open), up = open >= 0.5;
      const lid = () => {
        g.beginPath(); g.moveTo(-180, -290); g.lineTo(180, -290); g.lineTo(ew, ey); g.lineTo(-ew, ey); g.closePath(); paint(g, up ? inside : lidCol);
        if (!up) { rr(g, -ew - 4, ey - 4, ew * 2 + 8, 24, 5); paint(g, lidCol); } else { rr(g, -ew - 3, ey - 16, ew * 2 + 6, 18, 5); paint(g, lidCol); }
      };
      if (layer !== 'front') {
        g.beginPath(); g.moveTo(-180, -290); g.lineTo(180, -290); g.lineTo(210, -230); g.lineTo(-210, -230); g.closePath(); paint(g, inside);
        if (up) lid();
      }
      if (layer !== 'back') {
        rr(g, -210, -230, 420, 230, 8); paint(g, col);
        g.save(); g.lineWidth = lw * 0.8; g.globalAlpha *= 0.55; seg(g, -186, -36, 186, -36); g.restore();
        if (!up) lid();
        // the latch: a staple on the front, a hasp on the lid's edge
        g.save(); g.lineWidth = lw * 0.9; rr(g, -9, -196, 18, 24, 6); g.stroke(); g.restore();
        if (!up) { g.save(); g.translate(0, ey + 8); g.rotate(-Math.PI * 0.72 * (1 - latch)); rr(g, -17, -6, 34, 60, 7); paint(g, metal); rr(g, -6, 20, 12, 24, 5); g.fillStyle = col; g.fill(); g.stroke(); g.restore(); }
      }
      return { rect: { x: -210, y: -230, w: 420, h: 230 }, mouth: { x: 0, y: -260 }, inside: { x: 0, y: -112 }, latch: { x: 0, y: -196 }, top: { x: 0, y: up ? ey - 16 : -290 }, base: { x: 0, y: 0 } };
    });
  }
  // Row 12: the envelope drops out of the desk's reach and a latch clicks. (x, y) = the middle of the box's base, s its
  // scale; from = where the envelope starts (page px; default 330 s above the box's mouth).
  CUES.takeDrop = { drop: 0, lid: 0.9, latch: 1.4 };
  BUILD.takeDrop = ['Before drop: the box stands open and the envelope waits at opts.from. drop: it falls (6 drawings, gathering speed, turning a little) and goes down inside the box.',
    'lid: the lid comes down (3 drawings). latch: the hasp swings down over its staple (2 drawings) and two small ticks mark the click. HOLD: shut.'];
  function takeDrop(g, x, y, s, o) {
    o = o || {}; s = s || 1; const c = cuesOf('takeDrop', o), t = o.t, lw = o.lw != null ? o.lw : LW;
    const dD = since(t, c.drop), dL = since(t, c.lid), dK = since(t, c.latch), es = (o.envScale || 0.78) * s;
    const open = dL < 0 ? 1 : dL >= 3 ? 0 : [0.7, 0.3, 0.06][dL], latch = dK < 0 ? 0 : dK >= 2 ? 1 : [0.45, 0.9][dK];
    const from = o.from || { x: x - 30 * s, y: y - 590 * s }, into = { x, y: y - 108 * s };
    const bo = { open, latch, lw, ink: o.ink, colour: o.colour, inside: o.inside, lid: o.lid, metal: o.metal };
    const A = latchBox(g, x, y, s, Object.assign({ layer: 'back' }, bo));
    let env = null;
    if (o.envelope !== false) {
      const u = dD < 0 ? 0 : Math.min(1, (dD + 1) / 6), uu = u * u, ex = lerp(from.x, into.x, u), ey = lerp(from.y, into.y, uu);
      g.save(); g.beginPath(); g.rect(x - 2000, y - 4000, 4000, 4000 - 4 * s); g.clip();
      env = envelope(g, ex, ey, es, { rot: lerp(o.rot == null ? -0.1 : o.rot, 0.04, u) + (dD >= 0 && dD < 6 ? [0.05, -0.04][dD % 2] : 0), lw, seal: o.seal, figure: o.figure });
      g.restore();
    }
    latchBox(g, x, y, s, Object.assign({ layer: 'front' }, bo));
    if (dK >= 1 && dK < 3) { g.save(); g.strokeStyle = C_(o.ink, 'line'); g.lineWidth = lw; g.lineCap = 'round'; const ly = y - 214 * s, r0 = (34 + 8 * (dK - 1)) * s; for (const sx of [-1, 1]) { seg(g, x + sx * r0, ly - 16 * s, x + sx * (r0 + 22 * s), ly - 30 * s); seg(g, x + sx * (r0 + 4 * s), ly + 8 * s, x + sx * (r0 + 28 * s), ly + 8 * s); } g.restore(); }
    return { box: A.rect, mouth: A.mouth, latch: A.latch, envelope: env ? env.rect : null, shut: dL >= 3, latched: dK >= 2, landed: dD >= 5 };
  }

  // ================================================================== SMALL PROPS (rows 23-25)
  // A compact camera, front on (no brand, no words): origin its centre, 240 x 152 at s = 1. dir 1 | -1 = the side its
  // lens sits toward; the grip and the shutter button are on the other side (the hand's). Also takes Family's
  // cameraHand rect: camera(g, {x, y, w, h, dir}) (pass `camera: POPW.ep02.camera`).
  // its colours: 'paper' (the default, D1: it reads against Nora's slate cardigan, the plum kitchen and cameraHand's
  // nightDeep sleeve) and 'slate' (the earlier default)
  const CAM_LOOK = {
    paper: { body: TOK.paper, top: TOK.slatePale, shutter: TOK.slatePale, grip: TOK.slatePale, flash: TOK.rule, rim: TOK.rule, barrel: TOK.nightDeep, glass: TOK.ink },
    slate: { body: TOK.slate, top: TOK.slatePale, shutter: TOK.rule, grip: TOK.soft, flash: TOK.line, rim: TOK.rule, barrel: TOK.ink, glass: TOK.nightDeep },
  };
  function camera(g, x, y, s, o) {
    if (x && typeof x === 'object') { o = Object.assign({ dir: x.dir }, y && typeof y === 'object' ? y : null); s = (x.w || 240) / 240; y = x.y; x = x.x; }
    o = o || {}; const d = o.dir === -1 ? -1 : 1;
    return prop(g, x, y, s, o, (lw, ink) => {
      g.scale(d, 1);
      const L = CAM_LOOK[o.look] || CAM_LOOK.paper, cc = (k, opt) => C_(o[opt || k], L[k]);
      rr(g, -72 - 15, -76 - 13, 30, 16, 5); paint(g, cc('shutter'));                          // the shutter button (hand side)
      rr(g, 40, -76 - 9, 46, 12, 4); paint(g, TOK.soft);                                       // a dial
      rr(g, -120, -76, 240, 152, 16); paint(g, cc('body', 'colour'));                          // the body
      g.save(); rr(g, -120, -76, 240, 152, 16); g.clip(); g.fillStyle = cc('top'); g.fillRect(-120, -76, 240, 34); g.restore();
      g.save(); g.lineWidth = lw * 0.8; seg(g, -120, -42, 120, -42); g.restore(); rr(g, -120, -76, 240, 152, 16); g.stroke();
      rr(g, -112, -30, 44, 98, 10); paint(g, cc('grip'));                                      // the grip
      rr(g, 58, -68, 44, 20, 4); paint(g, L.flash); rr(g, -8, -68, 26, 20, 4); paint(g, TOK.nightDeep);   // a flash window, the viewfinder
      const lx = 30, ly = 18;
      g.beginPath(); g.arc(lx, ly, 52, 0, TAU); paint(g, cc('rim')); g.beginPath(); g.arc(lx, ly, 40, 0, TAU); paint(g, cc('barrel'));   // the lens: its rim, the barrel
      g.beginPath(); g.arc(lx, ly, 26, 0, TAU); paint(g, cc('glass'), false); g.save(); g.strokeStyle = TOK.slatePale; g.lineWidth = 4; g.beginPath(); g.arc(lx, ly, 17, Math.PI * 1.08, Math.PI * 1.5); g.stroke(); g.restore();
      return { rect: { x: -120, y: -76, w: 240, h: 152 }, lens: { x: d * lx, y: ly }, button: { x: d * -72, y: -89 }, grip: { x: d * -90, y: 19 }, centre: { x: 0, y: 0 } };
    });
  }
  // one note mark: a tilted head, a stem, a flag. (x, y) = the head's centre; h = the note's height
  function noteMark(g, x, y, h, o) {
    o = o || {}; const hw = h * 0.22;
    g.save(); g.translate(x, y); g.fillStyle = g.strokeStyle = C_(o.ink, 'ink'); g.lineCap = 'round'; g.lineWidth = Math.max(2, h * 0.055);
    g.beginPath(); g.ellipse(0, 0, hw, hw * 0.72, -0.4, 0, TAU); g.fill(); seg(g, hw * 0.9, -hw * 0.2, hw * 0.9, -h * 0.86);
    if (o.flag !== false) { g.beginPath(); g.moveTo(hw * 0.9, -h * 0.86); g.quadraticCurveTo(hw * 2.5, -h * 0.66, hw * 1.9, -h * 0.34); g.quadraticCurveTo(hw * 2.0, -h * 0.58, hw * 0.9, -h * 0.66); g.closePath(); g.fill(); }
    g.restore();
  }
  // The solo invitation: a card with one note mark on it and nothing to read. Origin its centre; 280 x 190 at s = 1.
  function invitation(g, x, y, s, o) {
    o = o || {};
    return prop(g, x, y, s, o, (lw, ink) => {
      rr(g, -140, -95, 280, 190, 8); paint(g, C_(o.paper, 'paper'));
      g.save(); g.strokeStyle = C_(o.trim, 'moss'); g.lineWidth = 3; rr(g, -126, -81, 252, 162, 4); g.stroke(); g.restore();
      noteMark(g, -8, 22, 84, { ink: TOK.ink });
      g.fillStyle = TOK.rule; rr(g, -70, 54, 140, 8, 4); g.fill(); rr(g, -46, 68, 92, 6, 3); g.fill();
      return { rect: { x: -140, y: -95, w: 280, h: 190 }, centre: { x: 0, y: 0 }, note: { x: -8, y: -10 } };
    });
  }
  // The choir poster: beautifully lettered, and nothing on it can be read: ornament, note marks, ruled bars where the
  // words would be. Origin its centre; 320 x 440 at s = 1. No ochre, no red.
  function choirPoster(g, x, y, s, o) {
    o = o || {};
    return prop(g, x, y, s, o, (lw, ink) => {
      rr(g, -160, -220, 320, 440, 6); paint(g, C_(o.paper, 'paper'));
      g.save(); g.lineCap = 'round'; g.lineJoin = 'round';
      g.strokeStyle = TOK.moss; g.lineWidth = 6; g.strokeRect(-142, -202, 284, 404); g.strokeStyle = TOK.mossDeep; g.lineWidth = 1.6; g.strokeRect(-132, -192, 264, 384);
      for (const sx of [-1, 1]) for (const sy of [-1, 1]) { g.fillStyle = TOK.plum; g.beginPath(); g.arc(sx * 142, sy * 202, 9, 0, TAU); g.fill(); }
      // a flourish at the top: two scrolls about a lozenge
      g.strokeStyle = TOK.plum; g.lineWidth = 4;
      for (const sx of [-1, 1]) { g.beginPath(); g.moveTo(sx * 14, -150); g.bezierCurveTo(sx * 50, -186, sx * 104, -176, sx * 100, -146); g.bezierCurveTo(sx * 97, -126, sx * 70, -128, sx * 74, -146); g.stroke();
        g.beginPath(); g.moveTo(sx * 14, -150); g.bezierCurveTo(sx * 44, -128, sx * 60, -118, sx * 112, -122); g.stroke(); }
      g.fillStyle = TOK.plumDeep; g.beginPath(); g.moveTo(0, -166); g.lineTo(11, -150); g.lineTo(0, -134); g.lineTo(-11, -150); g.closePath(); g.fill();
      // a wreath of leaves round three note marks
      for (let i = 0; i < 18; i++) { const a = i / 18 * TAU; g.save(); g.translate(Math.cos(a) * 84, -18 + Math.sin(a) * 84); g.rotate(a + 0.9); g.fillStyle = i % 2 ? TOK.moss : TOK.mossDeep; g.beginPath(); g.ellipse(0, 0, 14, 6, 0, 0, TAU); g.fill(); g.restore(); }
      noteMark(g, -40, 4, 60, { ink: TOK.ink }); noteMark(g, -2, -12, 70, { ink: TOK.ink }); noteMark(g, 36, 6, 56, { ink: TOK.ink });
      // where the words would be: a ribbon and ruled bars, an ornament line
      g.fillStyle = TOK.slate; g.beginPath(); g.moveTo(-112, 94); g.lineTo(112, 94); g.lineTo(100, 110); g.lineTo(112, 126); g.lineTo(-112, 126); g.lineTo(-100, 110); g.closePath(); g.fill();
      g.fillStyle = TOK.paper; for (let i = 0; i < 7; i++) { g.beginPath(); g.arc(-66 + i * 22, 110, i % 2 ? 3 : 5, 0, TAU); g.fill(); }
      g.fillStyle = TOK.plumPale; rr(g, -84, 142, 168, 9, 4.5); g.fill(); g.fillStyle = TOK.rule; rr(g, -60, 160, 120, 7, 3.5); g.fill();
      g.strokeStyle = TOK.mossDeep; g.lineWidth = 2; g.beginPath(); for (let i = 0; i <= 12; i++) { const px = -72 + i * 12, py = 182 + (i % 2 ? -4 : 4); if (i) g.lineTo(px, py); else g.moveTo(px, py); } g.stroke();
      g.restore();
      return { rect: { x: -160, y: -220, w: 320, h: 440 }, centre: { x: 0, y: 0 }, top: { x: 0, y: -220 } };
    });
  }
  // A birthday cake with candles. Origin = the middle of its base (on the table); 300 wide at s = 1. candles n
  // (default 3, 4, 5 for variant 0, 1, 2), variant 0-2 (plum, moss or slate icing), lit false = no flames,
  // t = the flames lean on 2s (every 3 drawings). The flames are `line`, never ochre. Also takes Family's rect:
  // cake(g, {x, y, w, candles}) (pass `cake: POPW.ep02.cake`).
  function cake(g, x, y, s, o) {
    if (x && typeof x === 'object') { o = Object.assign({ candles: x.candles }, y && typeof y === 'object' ? y : null); s = (x.w || 300) / 300; y = x.y; x = x.x; }
    o = o || {}; const v = (((o.variant | 0) % 3) + 3) % 3, n = Math.max(0, o.candles == null ? [3, 4, 5][v] : o.candles | 0), fam = [[TOK.plum, TOK.plumDeep], [TOK.moss, TOK.mossDeep], [TOK.slate, TOK.night]][v];
    return prop(g, x, y, s, o, (lw, ink) => {
      rr(g, -186, -16, 372, 16, 8); paint(g, TOK.rule);                                   // the plate
      rr(g, -150, -122, 300, 108, 12); paint(g, TOK.cream);                               // the cake
      g.save(); rr(g, -150, -122, 300, 108, 12); g.clip(); g.fillStyle = fam[0]; g.fillRect(-150, -74, 300, 22); g.fillStyle = fam[1]; for (let i = 0; i < 9; i++) { g.beginPath(); g.arc(-132 + i * 33, -63, 5, 0, TAU); g.fill(); }
      g.fillStyle = TOK.paper; g.fillRect(-150, -124, 300, 22); for (let i = 0; i < 8; i++) { g.beginPath(); g.arc(-131 + i * 37.5, -102, 18.5, 0, Math.PI); g.fill(); } g.restore();
      g.save(); g.lineWidth = lw * 0.8; g.beginPath(); g.moveTo(-150, -102); for (let i = 0; i < 8; i++) g.arc(-131 + i * 37.5, -102, 18.5, Math.PI, 0, true); g.stroke(); g.restore();
      rr(g, -150, -122, 300, 108, 12); g.stroke();
      const flames = [], lean = o.t == null ? 0 : [0, 1, 0, -1][Math.floor(D(o.t) / 3) % 4];
      for (let i = 0; i < n; i++) {
        const cx = n === 1 ? 0 : -108 + i * (216 / (n - 1)), top = -122 - 58;
        rr(g, cx - 6, top, 12, 60, 3); paint(g, [TOK.slatePale, TOK.mossPale, TOK.plumPale][(i + v) % 3]);
        g.save(); g.lineWidth = lw * 0.8; seg(g, cx, top, cx, top - 8); g.restore();
        if (o.lit !== false) { const l = lean * (i % 2 ? -3 : 3); g.beginPath(); g.moveTo(cx + l, top - 44); g.quadraticCurveTo(cx + 12, top - 20, cx, top - 6); g.quadraticCurveTo(cx - 12, top - 20, cx + l, top - 44); g.closePath(); paint(g, TOK.line); flames.push({ x: cx + l / 2, y: top - 24 }); }
      }
      return { rect: { x: -150, y: -122, w: 300, h: 122 }, top: { x: 0, y: -122 }, flames, candles: n, plate: { x: -186, y: -16, w: 372, h: 16 } };
    });
  }
  // The photograph on the back of a ticket: a print with a white edge, a plain wall and risers. rect = where it goes
  // ({x, y, w, h}; the Machine's ticket passes one to its `photo` callback). opts.photo(g, inner) draws the choir
  // (Family's crowd) inside `inner`; without it, a plain choir in three rows with a gap in the second row.
  function photoFrame(g, r, o) {
    o = o || {}; const m = Math.max(3, Math.min(r.w, r.h) * (o.edge == null ? 0.05 : o.edge)), inner = { x: r.x + m, y: r.y + m, w: r.w - 2 * m, h: r.h - 2 * m };
    let out = null;
    g.save(); g.lineJoin = 'round';
    g.fillStyle = C_(o.paper, 'paper'); g.fillRect(r.x, r.y, r.w, r.h);
    g.save(); g.beginPath(); g.rect(inner.x, inner.y, inner.w, inner.h); g.clip();
    g.fillStyle = C_(o.wall, 'mossPale'); g.fillRect(inner.x, inner.y, inner.w, inner.h); g.fillStyle = C_(o.floor, 'mossDeep'); g.fillRect(inner.x, inner.y + inner.h * 0.84, inner.w, inner.h * 0.16 + 1);
    if (typeof o.photo === 'function') out = o.photo(g, { x: inner.x + inner.w * 0.04, y: inner.y + inner.h * 0.1, w: inner.w * 0.92, h: inner.h * 0.86 });
    else {
      const rows = [6, 7, 6], hd = inner.h * 0.075, sp = inner.w / 8.2;
      for (let rI = 2; rI >= 0; rI--) for (let i = 0; i < rows[rI]; i++) {
        const cx = inner.x + inner.w / 2 + (i - (rows[rI] - 1) / 2) * sp, cy = inner.y + inner.h * (0.62 - rI * 0.17);
        if (rI === 1 && i === 3) { out = { gap: { x: cx - sp / 2, y: cy - hd * 1.4, w: sp, h: inner.h * 0.3 } }; continue; }
        g.fillStyle = TOK.slate; g.beginPath(); g.roundRect(cx - hd * 1.5, cy + hd * 0.9, hd * 3, inner.h, hd * 1.1); g.fill();
        g.fillStyle = TOK.cream; g.beginPath(); g.arc(cx, cy, hd, 0, TAU); g.fill();
        g.fillStyle = (i + rI) % 3 ? TOK.ink : TOK.soft; g.beginPath(); g.arc(cx, cy - hd * 0.1, hd * 1.04, Math.PI * 1.14, Math.PI * 1.86); g.closePath(); g.fill();
      }
    }
    g.restore();
    g.strokeStyle = C_(o.ink, 'ink'); g.lineWidth = o.lw != null ? o.lw : Math.max(1.2, LW * 0.7); g.strokeRect(inner.x, inner.y, inner.w, inner.h);
    g.restore();
    return { rect: r, inner, photo: out, gap: out && out.gap ? out.gap : null };
  }

  // ================================================================== exports
  studyD.CUES = CUES.studyD; studyD.BUILD = BUILD.studyD; studyD.TEXT = TEXT;
  studyB.CUES = CUES.studyB; studyB.BUILD = BUILD.studyB; studyBSquare.CUES = CUES.studyBSquare; studyBSquare.BUILD = BUILD.studyBSquare;
  studyBScreens.CUES = CUES.studyBScreens; studyBScreens.BUILD = BUILD.studyBScreens;
  K.add('graphic', 'studyB', studyB); K.add('graphic', 'studyBSquare', studyBSquare); K.add('graphic', 'studyBScreens', studyBScreens);
  K.add('prop', 'labSquare', labSquare); K.add('prop', 'shockMark', shockMark); K.add('prop', 'labButton', labButton); K.add('prop', 'labFinger', labFinger);
  K.add('prop', 'labScreen', labScreen); K.add('prop', 'thoughtBubble', thoughtBubble); K.add('prop', 'foldSquare', foldSquare);
  studyA.CUES = CUES.studyA; studyA.BUILD = BUILD.studyA;
  K.add('graphic', 'studyA', studyA); K.add('prop', 'outline', outline); K.add('prop', 'selfPortrait', selfPortrait); K.add('prop', 'imageCard', imageCard);
  K.add('prop', 'plainRoom', plainRoom); K.add('prop', 'tie', tie); K.add('prop', 'memoryFrame', memoryFrame);
  takeDrop.CUES = CUES.takeDrop; takeDrop.BUILD = BUILD.takeDrop;
  K.add('prop', 'books', books); K.add('prop', 'envelope', envelope); K.add('prop', 'latchBox', latchBox); K.add('graphic', 'takeDrop', takeDrop);
  K.add('prop', 'camera', camera); K.add('prop', 'noteMark', noteMark); K.add('prop', 'invitation', invitation); K.add('prop', 'choirPoster', choirPoster); K.add('prop', 'cake', cake); K.add('prop', 'photoFrame', photoFrame);
  K.add('graphic', 'sourceCard', sourceCard);
  K.add('graphic', 'studyD', studyD);
  K.add('graphic', 'anxietyCard', anxietyCard);
  K.add('prop', 'karaoke', karaoke);
  K.add('graphic', 'researchText', () => TEXT);
})(typeof window !== 'undefined' ? window : globalThis);
