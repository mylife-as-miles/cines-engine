/*!
 * pop_world.js — POPW, the world kit for "Pop Test"
 * Line-drawn places on flat colour, props, lettering and motion bits. Canvas 2D, 1920×1080 design space.
 * Deterministic: everything is seeded (mulberry32); time comes in as `t` seconds; motion steps at 12 fps.
 *
 * LOAD
 *   <script src="../kit/pop_world.js"></script>
 *   await POPW.ready;         // fonts start loading with the kit (or await POPW.loadFonts(base) for another folder)
 *                             // ../fonts/ relative to this script: Pacifico (title, OFL), Yellowtail
 *                             // (sub-script, Apache 2.0), Caveat Brush (handwrite, OFL). Inter is a system font.
 *
 * COLOUR
 *   POPW.C  butter pink violet tangerine tomato olive bottle sky black white
 *           tints: lilac lilacPale blush cream coral peach mint
 *   POPW.col(nameOrHex) -> hex          POPW.bg(g, colour [, x, y, w, h])  flat fill, whole canvas by default
 *   POPW.setPalette('editorial' | 'bright')   swaps POPW.C in place (the Round 3 shared map); every later draw
 *     uses it: place bgs/inks, prop colours, title and fx defaults, and bright hexes passed in directly.
 *     White line art becomes #F6EEDC; black stays. 'bright' restores the original values exactly.
 *     POPW.palette = current name; POPW.PALETTES = the two frozen maps.
 *
 * PLACES   const P = POPW.train(g, opts)   (or POPW.place('train', g, opts))
 *   -> { floorY, anchors, front(g?), hasFront, bg, ink }   draw characters, then P.front() for the Front layer.
 *   dining train street park kitchen bedroom office bar busStop skyline horizon   (POPW.PLACES lists them)
 *   opts (all optional):
 *     x, y        top-left in px (default 0, 0)        scale   1 = 1920×1080
 *     lw          line width in output px (default 2.75·scale, never under 1.15)
 *     bg, ink, accent   palette names or hex (each place has its own defaults, see POPW.DEFAULTS)
 *     t           seconds (window streaks, swinging straps, clock, drifting clouds)
 *     seed        varies the generated layouts       fill:false skips the bg     clip:false draws outside the box
 *     wobble      how much straight lines bow, as if drawn (default 1; 0 = ruler-straight)
 *   street, horizon:  scroll  (design px, seamless at any value; + = camera travelling right)
 *   train:   streaks (default true), speed (px/s, default 2600), sway (bool), frontPole (x or false); default bg mint
 *   park:    frameTree (front tree, default true)      horizon: horizonY (560), clouds (true), floorY (930)
 *   kitchen: front = island counter                     bedroom: inBed:true moves the blanket to the front layer
 *   office:  front = desk panel + monitor, clock (hours, default 10.1)
 *   bar:     counter:'front' (bartender behind it, default) | 'back' (counter + stools behind the cast)
 *   dining:  Sunday lunch, a long table side-on; the cast sits on the FAR side facing camera.
 *            seats (count, default 5, or an array of design x), boost ([px per seat]: cushions for small sitters),
 *            near (x or [x] of empty near-side chairs seen from behind, default [212]; false = none),
 *            cloth (true | colour: a short cloth over the edge; clothStripe), swing (lamp sways with t), lampOn, mismatch:false
 *            back = wall, window + cloud-tree, lamp, far chairs, rug. front() = tabletop slab (bg-filled, so laps
 *            tuck behind it), near table legs, near chair backs. Under the table stays open (legs, dog, phone).
 *            Layers: place -> cast -> P.front() -> table props (plates etc. sit ON the slab, so draw them last).
 *            anchors: seats [{x, y: seat top, h: seat height, floor, facing (toward the middle), boost, i}]
 *                     plates [{x, y, seat}] (plate base, one per seat)   spots [{x, y}] (between seats)
 *                     centre {x, y}   table {x, y: front edge, w, h, back}   under {x, y, w, h}   dog {x, y}
 *                     lamp, window, near [{x, y: floor, top}]
 *            POPW.sitAt(seat, POPP.cast[id] | legLength, scale) -> {x, y, facing, dangle}: the FEET position for
 *            POPP.figure(g, id, {x, y, scale, facing, pose:'sit'}) so the pelvis lands on the seat; dangle > 0
 *            means the feet hang above the floor (kids, Grandma), < 0 means legs too long for that seat.
 *   floorY is where feet stand. anchors are {x,y} points or {x,y,w,h} rects, already in output px.
 *
 * TABLE FROM ABOVE   const T = POPW.tableTop(g, opts)   (the overhead cutaway; works in output px in its box)
 *   opts: x, y, w, h (the box, default the frame), scale (default h/1080), t, bg (default bottle), ink (white),
 *         seats (count, default 4: long sides first, then ends; or [{side:'top'|'bottom'|'left'|'right', u:0-1}]),
 *         cloth (true | colour; default bg-filled), clothStripe, laid (lay plates, cutlery, glasses, dish, bread),
 *         phones ('up' | 'down', with laid), food ([per-seat plate food]), propScale (0.88), seed, lw, fill, clip
 *   look: flat field, cloth hem + tabletop edge in line, chair backs peeking past the cloth.
 *   -> {anchors: {table {x,y,w,h}, centre, dish, bread, extra, centreRot (rot for dishTop), s (prop scale),
 *       seats: [{side, plate, edge (hand entry on the table edge), hem, dir {x,y} (into the table),
 *                deg / rad (dir as an angle: deg is POPP.hand's angle), rot (pass to top props),
 *                fork, knife, napkin, glass, phone, chair}]}, bg, ink}
 *   Draw order: tableTop -> props (or laid:true) -> hands (POPP.hand at seat.edge, angle seat.deg).
 *   Top-down props (origin = centre, 'up' = away from the diner, rot: seat.rot):
 *   plateTop {food as plate} -> {centre, food[], potatoes[]}   glassTop {fill, drink}   forkTop   knifeTop {handle}
 *   napkinTop {colour, stripe}   breadBasketTop {n}   dishTop {kind:'bird'|'potatoes', t (steam)} -> {potatoes, handles}
 *   phoneTop {face:'up'|'down', glow (default true), screen:(g,w,h,t)=>{}, t}: face up = lit screen + soft glow
 *     ring breathing at 12 fps; the glow stays cyan in both palettes (POPW.GLOW), brightest thing in frame.
 *   POPW.cloudTree(g, x, groundY, size, {ink, fill (the bg colour), solid, seed, lw})   one tree, for your own sets
 *
 * PROPS    POPW.<prop>(g, x, y, s = 1, opts) -> anchors in output px
 *   s = 1 suits a cast member about 700 px tall at 1080p.  opts: rot (rad), flip, lw (output px, default 2.5),
 *   colour / colours, ink, t (s)
 *   phone {screen:(g,w,h,t)=>{} drawn clipped in screen space}   coffee {steam}   skateboard {deck, stripe}
 *   guitar   plant {sway}   tote {print}   sunglasses {lens}   bicycle {ride}   scooter   chair   sofa
 *   tv {screen}   laptop {view:'back'|'front', screen}   burger   noodles {steam}   balloons {n, colours}
 *   bubble(g, x, y, w, h, {text, tail:[x,y], font:'sans'|'hand', size, t})   (x, y = centre)
 *   TABLE (side-on, a touch from above; origin = bottom centre where it sits on the table):
 *   plate {food:['potato','potato','greens'] (slots left to right; null leaves a gap, also 'peas' 'carrot'),
 *          or potatoes:n, greens:bool|'peas', carrots; colour, rim}  -> {top, rim, food[], potatoes[]}
 *   potato (one roast potato, for a dog or a fork)   roastDish {kind:'bird'|'loaf', colour, steam|t}
 *   potatoBowl {n (0-6), colour, spoon, steam|t} -> potatoes[]   glass {fill 0-1, drink, kind:'tumbler'|'wine'}
 *   fruitBowl {phone: true|colour (lies face down on the fruit), phoneRot, colour} -> {drop, rim, phone, top}
 *   fork {potato:true} origin = the grip (tines up; turn it with rot) -> {grip, tip, end, potato}
 *   jug {colour, band, pour} -> {spout, handle}   dessert {colour, filling, icing, cherry, spoon} -> {top, plate, push}
 *   Origins: hand-held props at their centre (phone, coffee base, sunglasses bridge, tote handle top,
 *   balloons where the strings meet); floor props at the bottom centre.
 *
 * LETTERING
 *   POPW.title(g, text, x, y, size, {colours:[face, s1, s2, s3], stripes, shadowDepth, dir:[dx,dy],
 *              (default colours: white face, violet near shadow, black far; reads on sky, tomato, pink,
 *              tangerine, olive, bottle)  near, tilt, t, stagger, delay, outline, font:'script'|'sub'|'hand', align, boil})
 *     a 70s script with stacked offset shadows: s1 near, then s2 far with `stripes` bands of s3 (default 1);
 *     with t, letters drop in one by one (12 fps: stretch, squash, overshoot, settle) and then boil.
 *   POPW.label(g, text, x, y, size, {colour, weight, align, spacing, upper})   small clean sans (Inter)
 *   POPW.handwrite(g, text, x, y, size, {colour, t, cps, font:'hand'|'sub', align, rot})  doodle lettering
 *
 * MOTION BITS  POPW.fx.*  (12 fps; t = seconds since the bit started; loop:true repeats where it makes sense)
 *   speedLines(g,x,y,w,h,t,{colour,n,dir}) burst(g,x,y,r,t,{colours,points,hold}) sweat(g,x,y,s,t,{side})
 *   sparkle(g,x,y,s,t,{colour,n}) hearts(g,x,y,s,t,{colour,n}) notes(g,x,y,s,t,{colour,n})
 *   dust(g,x,y,s,t,{colour, bg})   (bg = the background colour, for the outline-only late frames)
 */
(function (root) {
  'use strict';
  const TAU = Math.PI * 2, W = 1920, H = 1080;

  // ------------------------------------------------------------------ colour
  const C = {
    butter: '#FFE47A', pink: '#FF99C2', violet: '#9466CF', tangerine: '#FF7A36', tomato: '#EE3F2C',
    olive: '#9EA33B', bottle: '#22492F', sky: '#6CC3F2', black: '#1B1820', white: '#FFFFFF',
    lilac: '#B08FEA', lilacPale: '#E6D6FF', blush: '#FFC9DF', cream: '#FFF3C9', coral: '#FF7C62',
    peach: '#FFB48A', mint: '#9FE3C8',
  };
  // Palettes (Round 3 shared map). setPalette() swaps the values inside C in place, so every draw (places,
  // props, titles, fx, defaults: all look colours up through C / col at draw time) follows the switch.
  const PALETTES = {
    bright: Object.freeze(Object.assign({}, C)),
    editorial: Object.freeze({
      butter: '#D8A84E', pink: '#D9957F', violet: '#7B5E8C', tangerine: '#D9783F', tomato: '#C4553D',
      olive: '#8A8A45', bottle: '#23432F', sky: '#5F7FA0', black: '#1B1820', white: '#F6EEDC',
      lilac: '#9C8AB0', lilacPale: '#DCD3E3', blush: '#E8C2B4', cream: '#F3E6C8', coral: '#D8775C',
      peach: '#E2A47F', mint: '#A9C9B5',
    }),
  };
  // phone-screen glow stays cyan in both palettes (matches the Look page), so it is the brightest thing in frame
  const GLOW = { bright: { glow: '#BFEFFF', glow2: '#7FD3F5' }, editorial: { glow: '#CDEFFA', glow2: '#86CFEA' } };
  const hexA = (hex, a) => { const h = hex.replace('#', ''), n = parseInt(h.length === 3 ? h.replace(/./g, m => m + m) : h.slice(0, 6), 16); return `rgba(${n >> 16 & 255},${n >> 8 & 255},${n & 255},${a})`; };
  const BRIGHT_HEX = {}; for (const k in PALETTES.bright) BRIGHT_HEX[PALETTES.bright[k].toUpperCase()] = k;
  let paletteName = 'bright';
  function setPalette(name) {
    const p = PALETTES[name]; if (!p) throw new Error('POPW.setPalette: unknown palette "' + name + '" (bright | editorial)');
    Object.assign(C, p); paletteName = name; return name;
  }
  // names resolve through C; a bright palette hex passed in directly is remapped too
  const col = (c, d) => {
    if (c == null || c === true) c = d;
    if (c && C[c]) return C[c];
    if (typeof c === 'string' && c[0] === '#') { const k = BRIGHT_HEX[c.toUpperCase()]; if (k) return C[k]; }
    return c;
  };

  // ------------------------------------------------------------------ determinism
  function rng(seed) {
    let a = (seed | 0) ^ 0x9E3779B9;
    return function () {
      a |= 0; a = (a + 0x6D2B79F5) | 0;
      let t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }
  const F12 = t => Math.floor((t || 0) * 12 + 1e-6);   // frame index at 12 fps
  const S12 = t => F12(t) / 12;                        // time snapped to 12 fps
  const hash = (a, b) => { let h = Math.imul((a | 0) ^ 0x45d9f3b, 0x27d4eb2d) ^ Math.imul((b | 0) + 0x165667b1, 0x85ebca6b); return (h ^ (h >>> 15)) | 0; };
  const mod = (a, n) => ((a % n) + n) % n;

  // ------------------------------------------------------------------ fonts
  const FONT = { script: 'POPW Script', sub: 'POPW Sub', hand: 'POPW Hand', sans: 'Inter' };
  const fontBase = (function () {
    try { const s = document.currentScript && document.currentScript.src; if (s) return new URL('../fonts/', s).href; } catch (e) { /* fall through */ }
    return '../fonts/';
  })();
  let fontsP = null;
  function loadFonts(base) {
    if (fontsP && !base) return fontsP;
    const b = base || fontBase;
    const list = [[FONT.script, 'Pacifico-Regular.ttf'], [FONT.sub, 'Yellowtail-Regular.ttf'], [FONT.hand, 'CaveatBrush-Regular.ttf']];
    fontsP = Promise.all(list.map(([fam, file]) => { const f = new FontFace(fam, `url("${b}${file}")`); document.fonts.add(f); return f.load(); }))
      .then(() => Promise.all(['400 24px Inter', '600 24px Inter', '700 24px Inter', '800 24px Inter'].map(s => document.fonts.load(s))))
      .then(() => true);
    return fontsP;
  }

  // ------------------------------------------------------------------ drawing helpers
  function rr(g, x, y, w, h, r) { g.beginPath(); g.roundRect(x, y, w, h, r); }
  function seg(g, x1, y1, x2, y2) { g.beginPath(); g.moveTo(x1, y1); g.lineTo(x2, y2); g.stroke(); }
  function dot(g, x, y, r, c) { g.fillStyle = c; g.beginPath(); g.arc(x, y, r, 0, TAU); g.fill(); }

  // A pen whose straight lines bow very slightly, seeded, so the line work feels drawn but stays steady.
  function mkPen(g, seed, wob) {
    const r = rng(seed), w = wob == null ? 1 : wob;
    const P = {
      r,
      to(x1, y1, x2, y2) {
        const dx = x2 - x1, dy = y2 - y1, L = Math.hypot(dx, dy) || 1;
        const b = (r() - 0.5) * 2 * Math.min(L * 0.006, 2.4) * w;
        g.quadraticCurveTo((x1 + x2) / 2 - dy / L * b, (y1 + y2) / 2 + dx / L * b, x2, y2);
      },
      line(x1, y1, x2, y2) { g.beginPath(); g.moveTo(x1, y1); P.to(x1, y1, x2, y2); g.stroke(); },
      poly(pts, close, fill) {
        g.beginPath(); g.moveTo(pts[0][0], pts[0][1]);
        for (let i = 1; i < pts.length; i++) P.to(pts[i - 1][0], pts[i - 1][1], pts[i][0], pts[i][1]);
        if (close) { const l = pts[pts.length - 1]; P.to(l[0], l[1], pts[0][0], pts[0][1]); g.closePath(); }
        if (fill) { g.fillStyle = fill; g.fill(); }
        g.stroke();
      },
      rect(x, y, w2, h, fill) { P.poly([[x, y], [x + w2, y], [x + w2, y + h], [x, y + h]], true, fill); },
      rrect(x, y, w2, h, rad, fill) { rr(g, x, y, w2, h, rad); if (fill) { g.fillStyle = fill; g.fill(); } g.stroke(); },
      circle(x, y, rad, fill) { g.beginPath(); g.ellipse(x, y, rad * (1 + (r() - 0.5) * 0.03 * w), rad * (1 + (r() - 0.5) * 0.03 * w), 0, 0, TAU); if (fill) { g.fillStyle = fill; g.fill(); } g.stroke(); },
      curve(pts) { // smooth open curve through points (quadratic midpoints)
        g.beginPath(); g.moveTo(pts[0][0], pts[0][1]);
        for (let i = 1; i < pts.length - 1; i++) { const m = [(pts[i][0] + pts[i + 1][0]) / 2, (pts[i][1] + pts[i + 1][1]) / 2]; g.quadraticCurveTo(pts[i][0], pts[i][1], m[0], m[1]); }
        const l = pts[pts.length - 1]; g.lineTo(l[0], l[1]); g.stroke();
      },
    };
    return P;
  }

  // Outline of a union of circles (clouds, tree crowns, puffs): stroke at 2×, fill over with `fill`.
  function blob(g, circles, ink, lw, fill, solid) {
    const path = () => { g.beginPath(); for (const c of circles) { g.moveTo(c[0] + c[2], c[1]); g.arc(c[0], c[1], c[2], 0, TAU); } };
    if (solid) { g.fillStyle = ink; path(); g.fill(); return; }
    g.save(); g.strokeStyle = ink; g.lineWidth = lw * 2; path(); g.stroke(); g.fillStyle = fill; path(); g.fill(); g.restore();
  }
  function crown(cx, cy, size, seed) {
    const r = rng(seed), out = [[cx, cy, size * 0.42]], n = 5 + Math.floor(r() * 3);
    for (let i = 0; i < n; i++) {
      const a = Math.PI * (0.92 + 1.16 * i / (n - 1)) + (r() - 0.5) * 0.25;
      const d = size * (0.3 + r() * 0.08);
      out.push([cx + Math.cos(a) * d * 1.15, cy + Math.sin(a) * d * 0.85, size * (0.22 + r() * 0.1)]);
    }
    out.push([cx - size * 0.22, cy + size * 0.14, size * 0.26], [cx + size * 0.24, cy + size * 0.12, size * 0.25]);
    return out;
  }
  // A cloud-tree: trunk line(s) + scalloped crown, outline or solid.
  function cloudTree(g, x, base, size, o) {
    const ink = o.ink, lw = o.lw, P = mkPen(g, o.seed || 1, 1), r = rng((o.seed || 1) + 7);
    const th = size * (0.75 + r() * 0.35), cy = base - th - size * 0.3;
    g.strokeStyle = ink; g.lineWidth = lw;
    if (size > 70 && !o.solid) {
      P.line(x - size * 0.05, base, x - size * 0.035, cy + size * 0.1);
      P.line(x + size * 0.05, base, x + size * 0.035, cy + size * 0.1);
      P.line(x + size * 0.02, cy + size * 0.36, x + size * 0.16, cy + size * 0.18);
    } else P.line(x, base, x, cy + size * 0.1);
    blob(g, crown(x, cy, size, o.seed || 1), ink, lw, o.fill, o.solid);
    if (!o.solid && size > 110) { // one small curl inside the crown
      g.beginPath(); g.arc(x - size * 0.1, cy - size * 0.02, size * 0.1, Math.PI * 0.9, Math.PI * 1.75); g.stroke();
    }
    return { x, y: cy };
  }

  // A house front in line. kind: 'pitch' | 'flat' | 'step'. small = horizon scale.
  function house(g, P, x, base, w, h, o) {
    const r = rng(o.seed || 3), small = !!o.small;
    P.line(x, base, x, base - h); P.line(x + w, base, x + w, base - h);
    const top = base - h;
    let peak = top;
    if (o.kind === 'pitch') {
      const rh = w * (0.3 + r() * 0.16); peak = top - rh;
      P.poly([[x - w * 0.04, top + 2], [x + w / 2, top - rh], [x + w * 1.04, top + 2]]);
      if (r() < 0.75) { const cx = x + w * (0.66 + r() * 0.12), cw = Math.max(8, w * 0.08); const y0 = top - rh * (1 - (cx - x - w / 2) / (w / 2 + w * 0.04)) + 4; P.poly([[cx, y0], [cx, top - rh * 0.95], [cx + cw, top - rh * 0.95], [cx + cw, y0 + cw * 0.8]]); }
    } else if (o.kind === 'step') {
      P.line(x - 4, top, x + w + 4, top);
      P.poly([[x + w * 0.2, top], [x + w * 0.2, top - h * 0.12], [x + w * 0.8, top - h * 0.12], [x + w * 0.8, top]]);
      if (small && r() < 0.6) P.line(x + w * 0.5, top - h * 0.12, x + w * 0.5, top - h * 0.3);
    } else {
      P.line(x - 6, top, x + w + 6, top); P.line(x - 6, top + (small ? 6 : 12), x + w + 6, top + (small ? 6 : 12));
    }
    // windows
    const ww = small ? Math.max(9, w * 0.13) : 46 + r() * 12, wh = small ? ww * 1.25 : 64 + r() * 14;
    const cols = small ? (w > 110 ? 3 : 2) : (w > 360 ? 3 : 2);
    const usableH = h - (small ? h * 0.42 : 170);
    const rows = Math.max(1, Math.floor(usableH / (wh + (small ? 10 : 46))));
    const gx = (w - cols * ww) / (cols + 1);
    const doorCol = o.door ? Math.floor(r() * cols) : -1;
    for (let j = 0; j < rows; j++) for (let i = 0; i < cols; i++) {
      const wx = x + gx + i * (ww + gx), wy = top + (small ? h * 0.16 : 50) + j * (wh + (small ? 10 : 46));
      if (r() < (small ? 0.1 : 0.12)) continue;
      P.rect(wx, wy, ww, wh);
      if (!small) {
        if (r() < 0.65) { P.line(wx + ww / 2, wy, wx + ww / 2, wy + wh); P.line(wx, wy + wh * 0.45, wx + ww, wy + wh * 0.45); }
        else if (r() < 0.5) { g.beginPath(); g.moveTo(wx + 4, wy + 4); g.quadraticCurveTo(wx + ww * 0.5, wy + wh * 0.5, wx + 6, wy + wh - 4); g.stroke(); }
        P.line(wx - 6, wy + wh + 6, wx + ww + 6, wy + wh + 6);
      } else if (r() < 0.5) P.line(wx + ww / 2, wy, wx + ww / 2, wy + wh);
    }
    let door = null;
    if (o.door) {
      const dw = small ? Math.max(12, w * 0.16) : 70 + r() * 16, dh = small ? h * 0.36 : 150 + r() * 20;
      const dx = Math.min(x + w - dw - (small ? 6 : 20), Math.max(x + (small ? 6 : 20), x + gx + Math.max(0, doorCol) * (ww + gx) + (ww - dw) / 2));
      g.beginPath(); g.moveTo(dx, base); g.lineTo(dx, base - dh + dw / 2); g.arc(dx + dw / 2, base - dh + dw / 2, dw / 2, Math.PI, 0); g.lineTo(dx + dw, base); g.stroke();
      if (!small) { dot(g, dx + dw - 14, base - dh * 0.45, 3.2, g.strokeStyle); P.line(dx - 12, base - 1, dx + dw + 12, base - 1); }
      door = { x: dx + dw / 2, y: base };
    }
    return { door, peak };
  }

  function lampPost(g, P, x, base, h) {
    const top = base - h;
    P.line(x, base, x, top + 40);
    g.beginPath(); g.moveTo(x, top + 40); g.quadraticCurveTo(x, top, x + 44, top + 4); g.stroke();
    P.poly([[x + 30, top + 6], [x + 62, top + 6], [x + 70, top + 30], [x + 22, top + 30]], true);
    P.line(x - 9, base, x + 9, base); P.line(x - 6, base - 26, x + 6, base - 26);
    return { x: x + 46, y: top + 30 };
  }

  // ------------------------------------------------------------------ place framework
  const DEFAULTS = {
    dining: { bg: 'sky', ink: 'white', accent: 'butter' },
    tableTop: { bg: 'bottle', ink: 'white', accent: 'butter' },
    train: { bg: 'mint', ink: 'violet', accent: 'violet', ink2: 'white' },
    street: { bg: 'pink', ink: 'white', accent: 'white' },
    park: { bg: 'olive', ink: 'white', accent: 'butter' },
    kitchen: { bg: 'butter', ink: 'tangerine', accent: 'tomato' },
    bedroom: { bg: 'violet', ink: 'blush', accent: 'butter' },
    office: { bg: 'sky', ink: 'white', accent: 'butter' },
    bar: { bg: 'bottle', ink: 'pink', accent: 'butter' },
    busStop: { bg: 'tomato', ink: 'white', accent: 'butter' },
    skyline: { bg: 'violet', ink: 'butter', accent: 'pink' },
    horizon: { bg: 'pink', ink: 'white', accent: 'white' },
  };

  function mapAnchors(a, f) {
    if (a == null) return a;
    if (Array.isArray(a)) return a.map(v => mapAnchors(v, f));
    if (typeof a === 'object') {
      if (typeof a.x === 'number' && typeof a.y === 'number') return f(a);
      const o = {}; for (const k in a) o[k] = mapAnchors(a[k], f); return o;
    }
    return a;
  }

  const PLACE = {};
  function makePlace(name, def) {
    PLACE[name] = def;
    return function (g, opts) {
      const o = Object.assign({}, opts || {}), d = DEFAULTS[name];
      const k = o.scale || 1, x = o.x || 0, y = o.y || 0;
      const lwOut = o.lw != null ? o.lw : Math.max(1.15, 2.75 * k);
      const F = { k, x, y, lw: lwOut / k, bg: col(o.bg, d.bg), ink: col(o.ink, d.ink), accent: col(o.accent, d.accent), ink2: col(o.ink2, d.ink2 || d.ink), seed: (o.seed || 0) * 7919 };
      const enter = (gg) => {
        gg.save(); gg.translate(x, y); gg.scale(k, k);
        if (o.clip !== false) { gg.beginPath(); gg.rect(0, 0, W, H); gg.clip(); }
        gg.lineCap = 'round'; gg.lineJoin = 'round'; gg.lineWidth = F.lw; gg.strokeStyle = F.ink;
      };
      let A;
      enter(g);
      if (o.fill !== false) { g.fillStyle = F.bg; g.fillRect(0, 0, W, H); }
      A = def.back(g, o, F, mkPen(g, 101 + F.seed + name.length * 13, o.wobble));
      g.restore();
      const xf = p => { const q = Object.assign({}, p); q.x = x + p.x * k; q.y = y + p.y * k; if (q.w != null) q.w *= k; if (q.h != null) q.h *= k; if (q.r != null) q.r *= k; if (q.floor != null) q.floor = y + p.floor * k; if (q.top != null) q.top = y + p.top * k; if (q.back != null) q.back = y + p.back * k; if (q.boost != null) q.boost *= k; return q; };
      const res = { name, floorY: y + A.floorY * k, anchors: mapAnchors(A.anchors || {}, xf), bg: F.bg, ink: F.ink, hasFront: !!def.front };
      res.front = function (g2) {
        if (!def.front) return;
        const gg = g2 || g; enter(gg);
        def.front(gg, o, F, mkPen(gg, 202 + F.seed + name.length * 13, o.wobble), A);
        gg.restore();
      };
      return res;
    };
  }

  // ------------------------------------------------------------------ TRAIN
  const trainBack = function (g, o, F, P) {
    const floorY = 930, t = o.t || 0, ink = F.ink, hi = F.ink2;
    // ceiling edge: one long gentle arch, and two light strips
    g.beginPath(); g.moveTo(-10, 112); g.quadraticCurveTo(W / 2, 88, W + 10, 112); g.stroke();
    P.rrect(300, 34, 420, 26, 13); P.rrect(1200, 34, 420, 26, 13);
    for (let x = 240; x < W; x += 480) P.line(x, 100, x, 148);
    // rail: one flat accent band
    g.fillStyle = F.accent; rr(g, -10, 147, W + 20, 11, 5); g.fill();
    // straps: short strap + ring, optionally swinging (12 fps)
    const straps = [], f = F12(t);
    for (let i = 0, x = 75; x < W; x += 150, i++) {
      if (Math.abs(x - 786) < 44 || Math.abs(x - 1134) < 44) continue;
      const a = o.sway ? Math.sin(f * 0.8 + i * 1.9) * 0.09 : 0, L = 40, rr2 = 17;
      const ex = x + Math.sin(a) * L, ey = 158 + Math.cos(a) * L;
      P.line(x, 158, ex, ey);
      const cx = x + Math.sin(a) * (L + rr2), cy = 158 + Math.cos(a) * (L + rr2);
      g.beginPath(); g.arc(cx, cy, rr2, 0, TAU); g.stroke();
      straps.push({ x: cx, y: cy });
    }
    // windows with passing streaks
    const wins = [{ x: 40, y: 262, w: 720, h: 300 }, { x: 1160, y: 262, w: 720, h: 300 }];
    // window outline: rounded, with a slight arch along the top like a curved carriage wall
    const winPath = (wn) => {
      const r0 = 58, x0 = wn.x, x1 = wn.x + wn.w, y0 = wn.y, y1 = wn.y + wn.h;
      g.beginPath(); g.moveTo(x0 + r0, y0 + 8); g.quadraticCurveTo((x0 + x1) / 2, y0 - 10, x1 - r0, y0 + 8);
      g.quadraticCurveTo(x1, y0 + 12, x1, y0 + r0 + 10); g.lineTo(x1, y1 - r0); g.quadraticCurveTo(x1, y1, x1 - r0, y1);
      g.lineTo(x0 + r0, y1); g.quadraticCurveTo(x0, y1, x0, y1 - r0); g.lineTo(x0, y0 + r0 + 10); g.quadraticCurveTo(x0, y0 + 12, x0 + r0, y0 + 8); g.closePath();
    };
    if (o.streaks !== false) {
      const r = rng(77 + F.seed), sp = o.speed == null ? 2600 : o.speed, tq = S12(t), span = W + 900, list = [];
      for (let i = 0; i < 18; i++) list.push({ x0: r() * span, y: 290 + r() * 250, len: 90 + r() * 420, th: r() < 0.5 ? 5 : 10 + r() * 8, c: r() < 0.55 ? hi : (r() < 0.6 ? F.accent : C.lilacPale) });
      for (const wn of wins) {
        g.save(); winPath(wn); g.clip();
        for (const s of list) {
          const sx = mod(s.x0 - sp * tq, span) - 450;
          g.fillStyle = s.c; rr(g, sx, s.y - s.th / 2, s.len, s.th, s.th / 2); g.fill();
        }
        g.restore();
      }
    }
    g.strokeStyle = ink;
    for (const wn of wins) {
      winPath(wn); g.stroke();
      g.strokeStyle = hi; P.line(wn.x + 46, wn.y + 74, wn.x + 92, wn.y + 28); P.line(wn.x + 62, wn.y + 96, wn.x + 128, wn.y + 30); g.strokeStyle = ink;
    }
    // door: two leaves, tall windows
    P.line(812, floorY, 812, 254); P.line(812, 254, 1108, 254); P.line(1108, 254, 1108, floorY);
    P.rrect(824, 266, 130, floorY - 272, 10); P.rrect(966, 266, 130, floorY - 272, 10);
    P.rrect(846, 300, 86, 270, 40); P.rrect(988, 300, 86, 270, 40);
    P.line(948, 640, 948, 720); P.line(972, 640, 972, 720);
    // poles beside the door
    const poles = [];
    for (const px of [786, 1134]) { P.line(px - 6, 158, px - 6, floorY); P.line(px + 6, 158, px + 6, floorY); g.beginPath(); g.ellipse(px, floorY, 16, 5, 0, 0, TAU); g.stroke(); poles.push({ x: px, y: 158 }); }
    // seats
    const seats = [];
    for (const wn of wins) {
      // one long bench: back and cushion as single shapes, seats marked by small seam ticks
      P.rrect(wn.x + 10, 600, wn.w - 20, 94, 40); P.rrect(wn.x + 2, 708, wn.w - 4, 34, 17);
      for (let i = 0; i < 4; i++) {
        const sx = wn.x + i * 180;
        if (i) { P.line(sx, 600, sx, 618); P.line(sx, 676, sx, 694); }
        seats.push({ x: sx + 90, y: 708 });
      }
      P.line(wn.x + 40, 742, wn.x + 40, floorY); P.line(wn.x + wn.w - 40, 742, wn.x + wn.w - 40, floorY);
    }
    P.line(-10, floorY, W + 10, floorY);
    return { floorY, anchors: { straps, poles, seats, door: { x: 812, y: 254, w: 296, h: floorY - 254 }, windows: wins } };
  };
  const trainFront = function (g, o, F, P) {
    if (o.frontPole === false) return;
    const px = o.frontPole == null ? 1560 : o.frontPole;
    g.fillStyle = F.bg; g.fillRect(px - 15, -10, 30, H + 20);
    P.line(px - 15, -10, px - 15, H + 10); P.line(px + 15, -10, px + 15, H + 10);
    g.strokeStyle = F.ink2; P.line(px - 5, 120, px - 5, 420); g.strokeStyle = F.ink;
    // one big strap close to camera
    const sx = px + 150; P.line(sx, -10, sx, 70); g.beginPath(); g.arc(sx, 104, 34, 0, TAU); g.stroke();
  };

  // ------------------------------------------------------------------ STREET (scrolls)
  const tileCache = {};
  function streetTile(seed) {
    const key = 'st' + seed; if (tileCache[key]) return tileCache[key];
    const r = rng(seed), items = [], PER = 3840;
    let x = 40, blocks = 0;
    while (x < PER - 360) {
      const n = 1 + Math.floor(r() * 3);
      for (let i = 0; i < n && x < PER - 300; i++) {
        const w = 250 + r() * 170, h = 300 + r() * 230;
        items.push({ type: 'house', x, w, h, kind: r() < 0.5 ? 'pitch' : (r() < 0.7 ? 'flat' : 'step'), seed: (r() * 1e9) | 0, door: r() < 0.8 });
        x += w;
      }
      blocks++;
      x += 60 + r() * 60;
      if (blocks % 2 === 0) { items.push({ type: 'lamp', x: x + 10 }); x += 120; }
      if (r() < 0.75) { const s = 120 + r() * 70; items.push({ type: 'tree', x: x + s * 0.55, size: s, seed: (r() * 1e9) | 0, solid: r() < 0.25 }); x += s * 1.2 + 30; }
      x += 40 + r() * 80;
    }
    return (tileCache[key] = { items, PER });
  }
  const streetBack = function (g, o, F) {
    const base = 800, floorY = 930, T = streetTile(11 + F.seed), s = o.scroll || 0;
    g.strokeStyle = F.ink; g.lineWidth = F.lw;
    const lamps = [], doors = [];
    const k0 = Math.floor((s - 600) / T.PER), k1 = Math.floor((s + W + 600) / T.PER);
    for (let kk = k0; kk <= k1; kk++) for (const it of T.items) {
      const x = it.x + kk * T.PER - s;
      if (x > W + 600 || x + (it.w || 200) < -600) continue;
      const P = mkPen(g, it.seed || (it.x | 0), o.wobble);
      if (it.type === 'house') { const h = house(g, P, x, base, it.w, it.h, it); if (h.door) doors.push(h.door); }
      else if (it.type === 'lamp') lamps.push(lampPost(g, P, x, base + 40, 560));
      else cloudTree(g, x, base, it.size, { ink: F.ink, lw: F.lw, fill: F.bg, seed: it.seed, solid: it.solid });
    }
    const P = mkPen(g, 5, o.wobble);
    P.line(-10, base, W + 10, base); P.line(-10, 1000, W + 10, 1000);
    for (let i = 0; i < 12; i++) { const x = mod(i * 320 + 90 - s, 3840) - 60; if (x < W + 40) P.line(x, 1000, x - 14, 1040); }
    return { floorY, anchors: { lamps, doors, pavement: { x: 0, y: base, w: W, h: 1000 - base } } };
  };

  // ------------------------------------------------------------------ HORIZON (scrolls)
  function horizonTile(seed) {
    const key = 'hz' + seed; if (tileCache[key]) return tileCache[key];
    const r = rng(seed), items = [], PER = 5760;
    let x = 80;
    while (x < PER - 200) {
      const k = r();
      if (k < 0.55) { const n = r() < 0.35 ? 2 : 1; for (let i = 0; i < n; i++) { const s = 46 + r() * 56; items.push({ type: 'tree', x: x + s * 0.5, size: s, seed: (r() * 1e9) | 0, solid: r() < 0.4 }); x += s * 0.9; } }
      else if (k < 0.86) { const n = 1 + Math.floor(r() * 3); for (let i = 0; i < n; i++) { const w = 60 + r() * 90; items.push({ type: 'house', x, w, h: 46 + r() * 70, kind: r() < 0.6 ? 'pitch' : (r() < 0.5 ? 'flat' : 'step'), seed: (r() * 1e9) | 0, door: r() < 0.6, small: true }); x += w; } }
      else if (k < 0.94) { const w = 46 + r() * 36; items.push({ type: 'tower', x, w, h: 150 + r() * 90, seed: (r() * 1e9) | 0 }); x += w; }
      else { items.push({ type: 'water', x: x + 40, seed: (r() * 1e9) | 0 }); x += 90; }
      x += 150 + r() * 380;
    }
    const clouds = [];
    for (let i = 0; i < 5; i++) clouds.push({ x: i * 1150 + r() * 500, y: 140 + r() * 220, s: 40 + r() * 40, seed: (r() * 1e9) | 0 });
    return (tileCache[key] = { items, PER, clouds, CPER: 5750 });
  }
  const horizonBack = function (g, o, F) {
    const hy = o.horizonY == null ? 560 : o.horizonY, floorY = o.floorY == null ? 930 : o.floorY;
    const T = horizonTile(21 + F.seed), s = o.scroll || 0;
    g.strokeStyle = F.ink; g.lineWidth = F.lw;
    if (o.clouds !== false) {
      const cs = s * 0.25 + S12(o.t || 0) * 6;
      for (let kk = Math.floor((cs - 300) / T.CPER); kk <= Math.floor((cs + W + 300) / T.CPER); kk++) for (const c of T.clouds) {
        const x = c.x + kk * T.CPER - cs; if (x < -300 || x > W + 300) continue;
        const r = rng(c.seed), circ = [];
        for (let i = 0; i < 4; i++) circ.push([x + (i - 1.5) * c.s * 0.62, c.y - (i === 1 || i === 2 ? c.s * 0.28 : 0) + r() * 6, c.s * (0.4 + r() * 0.16)]);
        blob(g, circ, F.ink, F.lw, F.bg, false);
      }
    }
    const k0 = Math.floor((s - 400) / T.PER), k1 = Math.floor((s + W + 400) / T.PER);
    const trees = [];
    for (let kk = k0; kk <= k1; kk++) for (const it of T.items) {
      const x = it.x + kk * T.PER - s; if (x > W + 300 || x + (it.w || 120) < -300) continue;
      const P = mkPen(g, it.seed, o.wobble);
      if (it.type === 'tree') { cloudTree(g, x, hy, it.size, { ink: F.ink, lw: F.lw, fill: F.bg, seed: it.seed, solid: it.solid }); trees.push({ x, y: hy }); }
      else if (it.type === 'house') house(g, P, x, hy, it.w, it.h, it);
      else if (it.type === 'tower') {
        P.rect(x, hy - it.h, it.w, it.h); const r = rng(it.seed);
        for (let yy = hy - it.h + 14; yy < hy - 24; yy += 22) for (let xx = x + 10; xx < x + it.w - 10; xx += 16) if (r() < 0.55) P.rect(xx, yy, 7, 9);
        P.line(x + it.w * 0.7, hy - it.h, x + it.w * 0.7, hy - it.h - 36);
      } else { // water tower
        P.rrect(x - 26, hy - 150, 52, 50, 8); P.poly([[x - 30, hy - 150], [x, hy - 176], [x + 30, hy - 150]]);
        P.line(x - 20, hy - 100, x - 30, hy); P.line(x + 20, hy - 100, x + 30, hy); P.line(x - 25, hy - 50, x + 25, hy - 50); P.line(x - 22, hy - 92, x + 27, hy - 4);
      }
    }
    mkPen(g, 9, o.wobble).line(-10, hy, W + 10, hy);
    return { floorY, anchors: { horizon: { x: 0, y: hy, w: W, h: 0 }, trees } };
  };

  // ------------------------------------------------------------------ PARK
  const parkBack = function (g, o, F, P) {
    const hy = 610, floorY = 930, ink = F.ink;
    // gentle grass edge
    g.beginPath(); g.moveTo(-10, hy + 6); g.quadraticCurveTo(480, hy - 22, 980, hy); g.quadraticCurveTo(1450, hy + 18, W + 10, hy - 8); g.stroke();
    // distant small trees
    [[110, 34, 1], [196, 26, 0], [1530, 40, 0], [1612, 30, 1], [1846, 44, 0]].forEach((d, i) => cloudTree(g, d[0], hy + 2, d[1], { ink, lw: F.lw, fill: F.bg, seed: 300 + i, solid: !!d[2] }));
    // path to the horizon
    g.beginPath(); g.moveTo(560, H + 10); g.bezierCurveTo(700, 860, 900, 700, 960, hy + 4); g.stroke();
    g.beginPath(); g.moveTo(1240, H + 10); g.bezierCurveTo(1080, 860, 1000, 700, 984, hy + 4); g.stroke();
    // mid trees
    cloudTree(g, 300, 760, 190, { ink, lw: F.lw, fill: F.bg, seed: 41 });
    cloudTree(g, 1730, 740, 160, { ink, lw: F.lw, fill: F.bg, seed: 42 });
    // bench (line), right of the path
    const bx = 1270, bw = 420, sy = 790;
    P.rrect(bx + 20, 660, bw - 40, 26, 10); P.rrect(bx + 20, 704, bw - 40, 26, 10);
    P.line(bx + 50, 730, bx + 50, sy); P.line(bx + bw - 50, 730, bx + bw - 50, sy);
    P.rrect(bx, sy, bw, 22, 9);
    P.line(bx + 30, sy + 22, bx + 22, floorY - 30); P.line(bx + bw - 30, sy + 22, bx + bw - 22, floorY - 30);
    g.beginPath(); g.moveTo(bx + 4, sy); g.quadraticCurveTo(bx - 20, 740, bx + 14, 730); g.stroke();
    g.beginPath(); g.moveTo(bx + bw - 4, sy); g.quadraticCurveTo(bx + bw + 20, 740, bx + bw - 14, 730); g.stroke();
    // a few tufts and flowers
    const tufts = [[140, 900], [470, 980], [1590, 1010], [1830, 900], [760, 760]];
    for (const [tx, ty] of tufts) { P.line(tx, ty, tx - 10, ty - 22); P.line(tx + 6, ty, tx + 8, ty - 28); P.line(tx + 12, ty, tx + 24, ty - 18); }
    for (const [fx, fy] of [[420, 840], [1160, 940], [1880, 1040]]) { P.line(fx, fy, fx, fy - 30); dot(g, fx, fy - 36, 7, F.accent); }
    // birds
    for (const [bx2, by] of [[700, 200], [760, 236], [1260, 150]]) { g.beginPath(); g.moveTo(bx2 - 16, by - 6); g.quadraticCurveTo(bx2 - 6, by - 10, bx2, by); g.quadraticCurveTo(bx2 + 6, by - 10, bx2 + 16, by - 6); g.stroke(); }
    return { floorY, anchors: { bench: { x: bx + bw / 2, y: sy, w: bw }, path: { x: 972, y: hy }, trees: [{ x: 300, y: 760 }, { x: 1730, y: 740 }] } };
  };
  const parkFront = function (g, o, F, P) {
    if (o.frameTree === false) return;
    g.strokeStyle = F.ink; g.lineWidth = F.lw;
    g.fillStyle = F.bg; g.beginPath(); g.moveTo(40, H + 10); g.lineTo(58, 300); g.lineTo(112, 300); g.lineTo(122, H + 10); g.fill();
    P.line(40, H + 10, 62, 300); P.line(122, H + 10, 108, 300); P.line(112, 470, 170, 390);
    blob(g, crown(80, 200, 400, 913), F.ink, F.lw, F.bg, false);
    g.beginPath(); g.arc(130, 190, 40, Math.PI * 0.9, Math.PI * 1.7); g.stroke();
  };

  // ------------------------------------------------------------------ KITCHEN
  const kitchenBack = function (g, o, F, P) {
    const floorY = 930, ct = 620, ink = F.ink;
    // window with a sill and a small cactus
    P.rrect(120, 170, 400, 300, 14); P.line(320, 170, 320, 470); P.line(120, 320, 520, 320); P.line(100, 486, 540, 486);
    P.poly([[420, 486], [426, 446], [466, 446], [472, 486]], true); P.rrect(434, 380, 26, 66, 13); P.rrect(412, 400, 18, 34, 9); P.line(430, 420, 434, 420);
    // hood over the stove
    P.line(720, 0, 720, 230); P.line(820, 0, 820, 230); P.poly([[660, 330], [720, 230], [820, 230], [880, 330]], true);
    // backsplash tiles
    for (let i = 0; i <= 4; i++) P.line(660 + i * 55, 470, 660 + i * 55, ct); for (const ty of [470, 520, 570]) P.line(660, ty, 880, ty);
    // upper cabinets + open shelf with jars
    P.rect(1060, 130, 400, 230); P.line(1260, 130, 1260, 360); dot(g, 1240, 330, 4, ink); dot(g, 1280, 330, 4, ink);
    P.line(1060, 430, 1460, 430);
    P.rrect(1090, 370, 44, 60, 10); P.rrect(1150, 384, 38, 46, 8); P.line(1150, 396, 1188, 396); P.rrect(1210, 360, 52, 70, 14);
    // counter, base cabinets, oven
    P.line(40, ct, 1480, ct); P.line(40, ct + 22, 1480, ct + 22); P.line(40, ct, 40, ct + 22); P.line(1480, ct, 1480, ct + 22);
    for (const cx of [70, 280]) { P.rect(cx, 670, 190, 220); dot(g, cx + 170, 700, 4, ink); }
    P.rrect(660, 680, 220, 210, 14); P.rrect(690, 740, 160, 110, 20); P.line(690, 712, 850, 712);
    for (let i = 0; i < 4; i++) { g.beginPath(); g.arc(690 + i * 54, 660, 8, 0, TAU); g.stroke(); }
    for (const cx of [930, 1150]) { P.rect(cx, 670, 200, 220); dot(g, cx + 20, 700, 4, ink); }
    P.line(1350, 670, 1350, 890); P.line(1360, 760, 1460, 760); P.line(1360, 840, 1460, 840);
    P.line(40, 905, 1480, 905);
    // tap over the sink
    g.beginPath(); g.moveTo(380, ct); g.lineTo(380, 540); g.arc(410, 540, 30, Math.PI, 0); g.lineTo(440, 560); g.stroke(); P.line(360, ct - 12, 400, ct - 12);
    // kettle and fruit bowl
    P.poly([[1010, ct], [1018, 552], [1070, 552], [1078, ct]], true); g.beginPath(); g.arc(1044, 552, 26, Math.PI, 0); g.stroke(); g.beginPath(); g.moveTo(1078, 580); g.lineTo(1104, 560); g.stroke();
    g.beginPath(); g.arc(1270, 590, 16, 0, TAU); g.stroke(); g.beginPath(); g.arc(1300, 586, 18, 0, TAU); g.stroke();
    g.fillStyle = F.bg; g.beginPath(); g.moveTo(1220, 594); g.quadraticCurveTo(1280, 650, 1340, 594); g.closePath(); g.fill(); g.stroke();
    // fridge
    P.rrect(1560, 200, 280, 705, 30); P.line(1560, 440, 1840, 440); P.line(1594, 300, 1594, 400); P.line(1594, 480, 1594, 620);
    dot(g, 1760, 280, 9, F.accent); dot(g, 1720, 330, 7, C.white); P.rect(1700, 520, 80, 70); P.line(1712, 540, 1764, 540); P.line(1712, 560, 1750, 560);
    P.line(-10, 905, 40, 905); P.line(1840, 905, W + 10, 905); P.line(1480, 905, 1560, 905);
    return { floorY, anchors: { counter: { x: 760, y: ct, w: 1440 }, stove: { x: 770, y: ct }, sink: { x: 400, y: ct }, fridge: { x: 1700, y: 905, w: 280, h: 705 }, window: { x: 320, y: 320 }, kettle: { x: 1044, y: 552 }, island: { x: 960, y: 720 } } };
  };
  const kitchenFront = function (g, o, F, P) {
    const top = 720;
    g.fillStyle = F.bg; g.fillRect(240, top, 1440, H - top + 10);
    P.line(220, top, 1700, top); P.line(220, top + 24, 1700, top + 24); P.line(220, top, 220, top + 24); P.line(1700, top, 1700, top + 24);
    P.line(260, top + 24, 260, H + 10); P.line(1660, top + 24, 1660, H + 10);
    for (const x of [620, 980, 1340]) P.line(x, top + 60, x, H + 10);
    dot(g, 600, top + 90, 4, F.ink); dot(g, 1000, top + 90, 4, F.ink);
  };

  // ------------------------------------------------------------------ BEDROOM
  const bedBlanket = function (g, P, F) {
    g.fillStyle = F.bg; g.beginPath(); g.moveTo(330, 712);
    g.quadraticCurveTo(420, 680, 520, 708); g.quadraticCurveTo(640, 734, 760, 700); g.quadraticCurveTo(830, 690, 838, 720);
    g.lineTo(846, 860); g.lineTo(310, 860); g.closePath(); g.fill(); g.stroke();
    P.line(420, 760, 470, 850); P.line(640, 750, 690, 850); g.strokeStyle = F.accent; P.line(316, 800, 842, 800); g.strokeStyle = F.ink;
  };
  const bedroomBack = function (g, o, F, P) {
    const floorY = 930, ink = F.ink;
    P.line(-10, 820, W + 10, 820);
    // window, night outside, curtains
    g.save(); rr(g, 1320, 170, 380, 380, 14); g.clip();
    g.fillStyle = F.accent; g.beginPath(); g.arc(1600, 280, 52, 0, TAU); g.fill(); g.fillStyle = F.bg; g.beginPath(); g.arc(1624, 262, 46, 0, TAU); g.fill();
    g.restore();
    P.rrect(1320, 170, 380, 380, 14); P.line(1510, 170, 1510, 550); P.line(1320, 360, 1700, 360); P.line(1300, 566, 1720, 566);
    for (const [sx, sy, ss] of [[1400, 240, 14], [1450, 420, 10], [1640, 470, 12]]) { P.line(sx - ss, sy, sx + ss, sy); P.line(sx, sy - ss, sx, sy + ss); }
    
    for (const side of [-1, 1]) {
      const x0 = side < 0 ? 1286 : 1734;
      g.beginPath(); g.moveTo(x0 + side * 22, 146); g.lineTo(x0 - side * 34, 146);
      g.bezierCurveTo(x0 - side * 70, 330, x0 - side * 80, 470, x0 - side * 20, 560); g.bezierCurveTo(x0 + side * 10, 640, x0 - side * 16, 700, x0 - side * 10, 780);
      g.lineTo(x0 + side * 30, 780); g.bezierCurveTo(x0 + side * 28, 600, x0 + side * 22, 400, x0 + side * 22, 146); g.closePath();
      g.fillStyle = F.bg; g.fill(); g.stroke();
      g.beginPath(); g.moveTo(x0 - side * 30, 590); g.quadraticCurveTo(x0, 600, x0 + side * 26, 580); g.stroke();
    }
    P.line(1250, 140, 1770, 140); dot(g, 1250, 140, 9, ink); dot(g, 1770, 140, 9, ink);
    // poster on the wall, slightly crooked
    g.save(); g.translate(470, 300); g.rotate(-0.05); P.rect(-110, -130, 220, 260); P.circle(0, -30, 46); P.line(-80, 70, -30, 30); P.line(-30, 30, 20, 70); P.line(20, 70, 80, 20); g.restore();
    // shelf with books and a small plant
    P.line(960, 380, 1200, 380); P.line(980, 380, 990, 400); P.line(1180, 380, 1170, 400);
    [[980, 90], [1012, 110], [1046, 96]].forEach(([bx, bh]) => P.rect(bx, 380 - bh, 28, bh));
    g.save(); g.translate(1100, 380); g.rotate(0.28); P.rect(-12, -100, 28, 100); g.restore();
    P.poly([[1150, 380], [1154, 340], [1186, 340], [1190, 380]], true); g.beginPath(); g.moveTo(1170, 340); g.quadraticCurveTo(1150, 300, 1158, 284); g.moveTo(1170, 340); g.quadraticCurveTo(1196, 304, 1188, 290); g.stroke();
    // bed
    P.rrect(120, 470, 660, 300, [80, 80, 10, 10]);
    P.rrect(150, 500, 600, 220, [56, 56, 6, 6]);
    P.rrect(96, 720, 750, 110, 26);
    P.line(110, 830, 120, 890); P.line(830, 830, 820, 890);
    g.fillStyle = F.bg; rr(g, 160, 650, 200, 76, 36); g.fill(); g.stroke(); P.line(200, 690, 230, 684);
    if (!o.inBed) bedBlanket(g, P, F);
    // bedside table + lamp
    P.rect(880, 690, 180, 200); P.line(880, 760, 1060, 760); dot(g, 970, 726, 4, ink); P.line(896, 890, 896, 900); P.line(1044, 890, 1044, 900);
    P.poly([[930, 690], [946, 650], [994, 650], [1010, 690]], true); P.line(970, 650, 970, 610); P.poly([[920, 610], [940, 540], [1000, 540], [1020, 610]], true);
    // rug
    g.beginPath(); g.ellipse(1340, 965, 380, 50, 0, 0, TAU); g.stroke(); g.beginPath(); g.ellipse(1340, 965, 330, 32, 0, 0, TAU); g.stroke();
    return { floorY, anchors: { bed: { x: 470, y: 720, w: 750 }, pillow: { x: 260, y: 690 }, lamp: { x: 970, y: 575 }, table: { x: 970, y: 690 }, window: { x: 1320, y: 170, w: 380, h: 380 }, rug: { x: 1340, y: 965 } } };
  };
  const bedroomFront = function (g, o, F, P) { if (o.inBed) bedBlanket(g, P, F); };

  // ------------------------------------------------------------------ OFFICE
  const officeBack = function (g, o, F, P) {
    const floorY = 930, ink = F.ink;
    P.line(-10, 820, W + 10, 820);
    // window with blinds half up
    P.rect(110, 140, 500, 430); P.line(90, 586, 630, 586);
    for (let y = 160; y <= 380; y += 26) P.line(124, y, 596, y);
    P.rrect(118, 396, 484, 14, 7); P.line(570, 150, 570, 470); P.circle(570, 482, 9);
    P.line(150, 520, 300, 470);
    // clock
    const hrs = o.clock == null ? 10.1 : o.clock;
    P.circle(1520, 210, 64); for (let i = 0; i < 4; i++) { const a = i * Math.PI / 2; P.line(1520 + Math.cos(a) * 50, 210 + Math.sin(a) * 50, 1520 + Math.cos(a) * 58, 210 + Math.sin(a) * 58); }
    const ha = (hrs % 12) / 12 * TAU - Math.PI / 2, ma = (hrs % 1) * TAU - Math.PI / 2 + (o.t ? S12(o.t) * 0.5 : 0);
    P.line(1520, 210, 1520 + Math.cos(ha) * 30, 210 + Math.sin(ha) * 30); P.line(1520, 210, 1520 + Math.cos(ma) * 46, 210 + Math.sin(ma) * 46);
    // shelf with binders
    P.line(1320, 430, 1760, 430);
    [[1340, 120, 0], [1376, 128, 0], [1412, 112, 0], [1448, 124, 0]].forEach(([bx, bh]) => { P.rect(bx, 430 - bh, 32, bh); P.circle(bx + 16, 430 - bh * 0.3, 6); });
    g.save(); g.translate(1488, 430); g.rotate(0.3); P.rect(0, -116, 32, 116); g.restore();
    P.rrect(1640, 380, 60, 50, 10); P.line(1660, 380, 1660, 360); P.line(1680, 380, 1680, 360);
    // tall plant in the corner
    P.poly([[1770, 900], [1758, 800], [1862, 800], [1850, 900]], true);
    for (const [lx, ly, a] of [[1790, 600, -0.4], [1830, 560, 0.1], [1860, 640, 0.6], [1800, 700, -0.8]]) { g.beginPath(); g.moveTo(1810, 800); g.quadraticCurveTo(1810, 720, lx, ly); g.stroke(); g.beginPath(); g.ellipse(lx, ly, 18, 46, a, 0, TAU); g.stroke(); }
    // desk
    const dt = 650;
    P.line(620, dt, 1360, dt); P.line(620, dt + 18, 1360, dt + 18); P.line(620, dt, 620, dt + 18); P.line(1360, dt, 1360, dt + 18);
    P.line(650, dt + 18, 650, 905); P.line(670, dt + 18, 670, 905);
    P.rect(1160, dt + 18, 180, 237); P.line(1160, 760, 1340, 760); P.line(1160, 840, 1340, 840); P.line(1230, 730, 1270, 730); P.line(1230, 800, 1270, 800);
    // mug and papers on the desk
    P.rrect(720, 596, 42, 54, 6); g.beginPath(); g.arc(764, 622, 13, -Math.PI / 2, Math.PI / 2); g.stroke();
    P.poly([[800, dt - 4], [930, dt - 4], [940, dt - 14], [810, dt - 14]], true);
    return { floorY, anchors: { desk: { x: 990, y: dt, w: 740 }, seat: { x: 900, y: 760 }, clock: { x: 1520, y: 210 }, window: { x: 110, y: 140, w: 500, h: 430 }, mug: { x: 741, y: 596 } } };
  };
  const officeFront = function (g, o, F, P) {
    const dt = 650;
    g.fillStyle = F.bg; g.fillRect(690, dt + 18, 460, 210);
    P.rect(690, dt + 18, 460, 210);
    // monitor at the right end of the desk, seen from the side
    g.fillStyle = F.bg; rr(g, 1010, 450, 220, 150, 12); g.fill(); g.stroke();
    P.line(1120, 600, 1120, 638); P.poly([[1080, 650], [1090, 638], [1150, 638], [1160, 650]], true);
    g.strokeStyle = F.accent; P.line(1040, 480, 1080, 480); P.line(1040, 500, 1150, 500); g.strokeStyle = F.ink;
  };

  // ------------------------------------------------------------------ BAR
  function bottle(g, P, x, base, kind) {
    if (kind === 0) { g.beginPath(); g.moveTo(x - 16, base); g.lineTo(x - 16, base - 70); g.quadraticCurveTo(x - 16, base - 92, x - 6, base - 100); g.lineTo(x - 6, base - 130); g.lineTo(x + 6, base - 130); g.lineTo(x + 6, base - 100); g.quadraticCurveTo(x + 16, base - 92, x + 16, base - 70); g.lineTo(x + 16, base); g.closePath(); g.stroke(); }
    else if (kind === 1) { P.rrect(x - 24, base - 70, 48, 70, 10); P.rect(x - 7, base - 92, 14, 22); P.line(x - 14, base - 50, x + 14, base - 50); }
    else if (kind === 2) { g.beginPath(); g.arc(x, base - 34, 34, 0, TAU); g.stroke(); P.rect(x - 7, base - 96, 14, 28); }
    else { P.rrect(x - 13, base - 84, 26, 84, 6); P.line(x, base - 84, x, base - 104); }
  }
  const barBack = function (g, o, F, P) {
    const floorY = 930, ink = F.ink, front = o.counter !== 'back';
    P.line(-10, 820, W + 10, 820);
    // neon glass (accent) between pendant lamps
    g.strokeStyle = F.accent;
    P.poly([[880, 60], [1040, 60], [960, 150]], true); P.line(960, 150, 960, 206); P.line(925, 208, 995, 208); g.beginPath(); g.arc(990, 52, 20, Math.PI * 0.8, Math.PI * 2.1); g.stroke();
    dot(g, 935, 88, 10, F.accent);
    g.strokeStyle = ink;
    for (const lx of [420, 1500]) { P.line(lx, -10, lx, 110); P.poly([[lx - 22, 110], [lx + 22, 110], [lx + 56, 170], [lx - 56, 170]], true); }
    // shelves with bottles
    const r = rng(55 + F.seed);
    for (const sy of [370, 530]) {
      P.line(220, sy, 1700, sy); P.line(220, sy + 12, 1700, sy + 12);
      for (const bx of [260, 1660]) P.line(bx, sy + 12, bx + (bx < 900 ? 16 : -16), sy + 34);
      let x = 270 + r() * 40;
      while (x < 1660) { if (r() < 0.72) bottle(g, P, x, sy, Math.floor(r() * 4)); x += 70 + r() * 70; if (r() < 0.22) x += 160; }
    }
    // stools and counter behind the cast
    const stools = [];
    if (!front) {
      barCounter(g, o, F, P, 640, 880);
      for (const sx of [480, 900, 1320]) {
        g.fillStyle = F.bg; g.beginPath(); g.ellipse(sx, 772, 72, 16, 0, 0, TAU); g.fill(); g.stroke();
        P.line(sx - 6, 788, sx - 6, 920); P.line(sx + 6, 788, sx + 6, 920); g.beginPath(); g.ellipse(sx, 864, 44, 9, 0, 0, TAU); g.stroke(); g.beginPath(); g.ellipse(sx, 924, 40, 7, 0, 0, TAU); g.stroke();
        stools.push({ x: sx, y: 772 });
      }
    }
    return { floorY, anchors: { counter: { x: 960, y: 640 }, stools, taps: { x: 1390, y: 560 }, shelves: [{ x: 960, y: 370 }, { x: 960, y: 530 }] } };
  };
  function barCounter(g, o, F, P, top, bottom) {
    g.fillStyle = F.bg; g.fillRect(-10, top, W + 20, bottom - top + 10);
    P.line(-10, top, W + 10, top); P.line(-10, top + 24, W + 10, top + 24);
    for (let x = 120; x < W; x += 300) { P.line(x, top + 56, x, bottom - 70); P.line(x + 12, top + 56, x + 12, bottom - 70); }
    P.line(-10, bottom - 40, W + 10, bottom - 40); for (let x = 260; x < W; x += 600) P.line(x, bottom - 40, x, bottom - 10);
    if (bottom < H) P.line(-10, bottom, W + 10, bottom);
    // taps on the counter
    for (const tx of [1340, 1390, 1440]) { P.line(tx, top, tx, top - 40); P.rrect(tx - 8, top - 92, 16, 52, 8); }
  }
  const barFront = function (g, o, F, P) { if (o.counter !== 'back') barCounter(g, o, F, P, 640, H + 80); };

  // ------------------------------------------------------------------ BUS STOP
  const busStopBack = function (g, o, F, P) {
    const floorY = 930, ink = F.ink;
    P.line(-10, 820, 398, 820); P.line(1304, 820, W + 10, 820); P.line(-10, 1000, W + 10, 1000); P.line(-10, 1014, W + 10, 1014);
    cloudTree(g, 150, 820, 170, { ink, lw: F.lw, fill: F.bg, seed: 81 });
    // shelter
    P.rrect(360, 196, 980, 26, 13);
    P.line(398, 222, 398, 905); P.line(412, 222, 412, 905); P.line(1290, 222, 1290, 905); P.line(1304, 222, 1304, 905);
    P.rect(430, 250, 846, 600);
    P.line(470, 330, 540, 270); P.line(480, 370, 580, 280);
    // poster inside the glass
    P.rrect(960, 300, 280, 400, 8); P.circle(1100, 440, 60); P.line(990, 560, 1210, 560);
    g.beginPath(); g.moveTo(990, 600); g.quadraticCurveTo(1045, 570, 1100, 600); g.quadraticCurveTo(1155, 630, 1210, 600); g.stroke();
    P.line(990, 660, 1100, 660);
    // bench
    P.rrect(470, 690, 440, 22, 9); P.line(500, 712, 500, 850); P.line(880, 712, 880, 850); P.line(490, 850, 510, 850); P.line(870, 850, 890, 850);
    // stop sign + timetable
    P.line(1560, 905, 1560, 300); P.circle(1560, 236, 60);
    g.fillStyle = ink; g.font = `700 34px ${FONT.sans}`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('BUS', 1560, 238);
    P.rrect(1520, 400, 80, 140, 8); for (let yy = 424; yy < 520; yy += 22) P.line(1534, yy, 1586, yy);
    // bin
    P.rrect(1700, 770, 90, 135, 12); P.line(1694, 790, 1796, 790); P.line(1720, 820, 1720, 880);
    return { floorY, anchors: { bench: { x: 690, y: 690, w: 440 }, sign: { x: 1560, y: 236 }, shelter: { x: 360, y: 196, w: 980, h: 709 }, poster: { x: 960, y: 300, w: 280, h: 400 } } };
  };

  // ------------------------------------------------------------------ SKYLINE
  const skylineBack = function (g, o, F, P) {
    const floorY = 930, base = 770, ink = F.ink, r = rng(61 + F.seed);
    g.fillStyle = F.accent; g.beginPath(); g.arc(1390, 360, 118, 0, TAU); g.fill();
    // one sparse row of towers with gaps of sky between; each filled with bg so it hides the sun
    const towers = [
      [40, 150, 300, 'grid'], [250, 120, 420, 'ribbon'], [430, 170, 230, 'dome'], [690, 110, 520, 'spire'],
      [860, 200, 300, 'bands'], [1120, 130, 380, 'water'], [1330, 160, 250, 'grid'], [1560, 120, 460, 'ribbon'], [1740, 190, 290, 'bands'],
    ];
    const tops = [];
    for (const [x0, w, h, kind] of towers) {
      const x = x0 + (r() - 0.5) * 30, top = base - h, Pb = mkPen(g, (r() * 1e9) | 0, o.wobble);
      g.fillStyle = F.bg; g.fillRect(x, top, w, h);
      Pb.line(x, base, x, top); Pb.line(x + w, base, x + w, top); Pb.line(x - 6, top, x + w + 6, top);
      if (kind === 'spire') { Pb.poly([[x + 20, top], [x + w / 2, top - 120], [x + w - 20, top]], false, F.bg); Pb.line(x + w / 2, top - 120, x + w / 2, top - 170); }
      else if (kind === 'dome') { g.fillStyle = F.bg; g.beginPath(); g.arc(x + w / 2, top, w * 0.32, Math.PI, 0); g.fill(); g.stroke(); Pb.line(x + w / 2, top - w * 0.32, x + w / 2, top - w * 0.32 - 30); }
      else if (kind === 'water') { const cx = x + w * 0.62; Pb.rrect(cx - 26, top - 70, 52, 44, 6, F.bg); Pb.poly([[cx - 30, top - 70], [cx, top - 94], [cx + 30, top - 70]], false, F.bg); Pb.line(cx - 18, top - 26, cx - 24, top); Pb.line(cx + 18, top - 26, cx + 24, top); }
      if (kind === 'grid') { for (let yy = top + 34; yy < base - 60; yy += 44) for (let xx = x + 22; xx < x + w - 30; xx += 34) { const q = r(); if (q < 0.08) { g.fillStyle = ink; g.fillRect(xx, yy, 14, 18); } else if (q < 0.3) Pb.rect(xx, yy, 14, 18); } }
      else if (kind === 'ribbon') { for (let xx = x + 26; xx < x + w - 20; xx += 34) Pb.line(xx, top + 40, xx, top + 40 + (h - 120) * (0.35 + r() * 0.5)); }
      else if (kind === 'bands') { for (let yy = top + 36; yy < base - 80; yy += 70) if (r() < 0.7) Pb.line(x + 22, yy, x + w - 22, yy); if (r() < 0.8) { g.fillStyle = ink; g.fillRect(x + w * 0.3, top + 36 + 70 * Math.floor(r() * 3) + 12, 16, 20); } }
      tops.push({ x: x + w / 2, y: top });
    }
    // birds
    for (const [bx, by] of [[560, 180], [610, 214], [1180, 120]]) { g.beginPath(); g.moveTo(bx - 16, by - 6); g.quadraticCurveTo(bx - 6, by - 10, bx, by); g.quadraticCurveTo(bx + 6, by - 10, bx + 16, by - 6); g.stroke(); }
    // rooftop: parapet, an aerial, a string of lights
    g.fillStyle = F.bg; g.fillRect(-10, 770, W + 20, H - 760);
    P.line(-10, 770, W + 10, 770); P.line(-10, 786, W + 10, 786); P.line(-10, 850, W + 10, 850);
    P.line(170, 770, 170, 470); P.line(120, 520, 220, 520); P.line(136, 570, 204, 570); P.line(110, 470, 230, 470);
    g.beginPath(); g.moveTo(170, 500); g.quadraticCurveTo(900, 660, 1760, 540); g.stroke(); P.line(1760, 540, 1760, 770);
    for (let i = 1; i < 12; i++) { const u = i / 12, bx = (1 - u) * (1 - u) * 170 + 2 * (1 - u) * u * 900 + u * u * 1760, by = (1 - u) * (1 - u) * 500 + 2 * (1 - u) * u * 660 + u * u * 540; dot(g, bx, by + 10, 8, i % 2 ? F.accent : ink); }
    return { floorY, anchors: { parapet: { x: 960, y: 770 }, sun: { x: 1390, y: 360, r: 118 }, aerial: { x: 170, y: 470 }, tops } };
  };

  // ------------------------------------------------------------------ DINING (Sunday lunch, side-on)
  // The table runs across the frame; the cast sits on the FAR side facing camera. Back layer: wall, window,
  // lamp, far chairs (backs peek round the diners), far table legs, rug. Front layer: the tabletop slab
  // (surface + edge, filled with bg so laps tuck behind it), near table legs, near chair backs. Under the
  // table is open, so legs, a dog and a phone in a lap stay visible.
  const DIN = { floorY: 930, back: 660, front: 694, face: 24, x0: 190, x1: 1730, seatY: 764, nearFloor: 1046 };
  function diningLayout(o) {
    const list = Array.isArray(o.seats) ? o.seats : null;
    const n = list ? list.length : Math.max(1, Math.min(8, o.seats == null ? 5 : o.seats | 0));
    const xs = list ? list.slice() : Array.from({ length: n }, (_, i) => n === 1 ? 960 : 340 + i * (1240 / (n - 1)));
    const boost = [].concat(o.boost || []);
    const seats = xs.map((x, i) => {
      const b = boost[i] || 0, y = DIN.seatY - b;
      return { x, y, h: DIN.floorY - y, floor: DIN.floorY, boost: b, facing: x <= 960 ? 1 : -1, side: 'far', i };
    });
    const nearL = o.near === false ? [] : [].concat(o.near == null ? [212] : o.near);
    return { seats, near: nearL.map(v => typeof v === 'number' ? { x: v } : v) };
  }
  const diningBack = function (g, o, F, P) {
    const ink = F.ink, fl = DIN.floorY, L = diningLayout(o), t = o.t || 0;
    // sparse wall: picture rail, skirting
    P.line(-10, 92, W + 10, 92);
    P.line(-10, 846, W + 10, 846); P.line(-10, 860, W + 10, 860);
    // three plates on the wall, left
    for (const [px, py, pr, deco] of [[300, 232, 56, 1], [440, 196, 40, 0], [432, 320, 42, 2]]) {
      P.circle(px, py, pr); P.circle(px, py, pr * 0.62);
      if (deco === 1) for (let i = 0; i < 5; i++) { const a = i / 5 * TAU - Math.PI / 2; dot(g, px + Math.cos(a) * pr * 0.3, py + Math.sin(a) * pr * 0.3, pr * 0.1, F.accent); }
      if (deco === 2) P.circle(px, py, pr * 0.3);
    }
    // window, with a cloud-tree outside (clipped)
    const wn = { x: 1330, y: 124, w: 380, h: 300 };
    g.save(); rr(g, wn.x, wn.y, wn.w, wn.h, 18); g.clip();
    P.line(wn.x - 10, 396, wn.x + wn.w + 10, 392);
    for (let i = 0; i < 9; i++) { const fx2 = wn.x + 14 + i * 44; P.line(fx2, 396, fx2, 366); }
    cloudTree(g, wn.x + 150, 470, 230, { ink, lw: F.lw, fill: F.bg, seed: 61 + (o.seed || 0) });
    cloudTree(g, wn.x + 318, 420, 74, { ink, lw: F.lw, fill: F.bg, seed: 64, solid: true });
    blob(g, [[wn.x + 300, 176, 22], [wn.x + 326, 168, 28], [wn.x + 354, 180, 20]], ink, F.lw, F.bg);
    g.restore();
    g.strokeStyle = ink;
    P.rrect(wn.x, wn.y, wn.w, wn.h, 18); P.line(wn.x + wn.w / 2, wn.y, wn.x + wn.w / 2, wn.y + wn.h); P.line(wn.x, wn.y + 132, wn.x + wn.w, wn.y + 132);
    P.rrect(wn.x - 22, wn.y + wn.h + 2, wn.w + 44, 16, 6);
    // pendant lamp over the middle (sways a touch with t when swing:true)
    const sw = o.swing ? Math.sin(F12(t) * 0.5) * 0.035 : 0;
    g.save(); g.translate(960, -10); g.rotate(sw); g.translate(-960, 10);
    P.line(960, -10, 960, 208);
    g.fillStyle = F.accent; g.beginPath(); g.moveTo(850, 300); g.bezierCurveTo(862, 230, 900, 206, 960, 206); g.bezierCurveTo(1020, 206, 1058, 230, 1070, 300); g.closePath(); g.fill(); g.stroke();
    P.line(842, 300, 1078, 300);
    g.beginPath(); g.arc(960, 302, 22, 0, Math.PI); g.fillStyle = C.white; g.fill(); g.stroke();
    if (o.lampOn !== false) for (const [a, r0] of [[0.28, 50], [0.5, 46], [0.72, 50]]) { const ang = Math.PI * a; P.line(960 + Math.cos(ang) * r0, 302 + Math.sin(ang) * r0, 960 + Math.cos(ang) * (r0 + 26), 302 + Math.sin(ang) * (r0 + 26)); }
    g.restore();
    // rug under the table
    P.rrect(120, 896, 1680, 112, 56);
    for (const rx of [120, 1800]) for (let i = 0; i < 6; i++) { const yy = 914 + i * 15, d = rx < 960 ? -1 : 1; P.line(rx + d * 2, yy, rx + d * 22, yy); }
    // far table legs (under the slab, behind the diners' legs)
    for (const lx of [278, 1642]) P.rrect(lx - 11, DIN.front + DIN.face - 4, 22, fl - 12 - (DIN.front + DIN.face - 4), 8);
    // far chairs: backs rise behind the diners; seat front + legs show under the table
    for (const s of L.seats) farChair(g, P, s, F, o);
    // the table's back edge shows between the diners (front() repaints the whole slab over them)
    P.line(DIN.x0 + 10, DIN.back, DIN.x1 - 10, DIN.back);
    // anchors (design units; makePlace maps them to output px)
    const plates = L.seats.map(s => ({ x: s.x + s.facing * 18, y: DIN.front - 10, seat: s.i }));
    const spots = []; for (let i = 0; i + 1 < L.seats.length; i++) spots.push({ x: (L.seats[i].x + L.seats[i + 1].x) / 2, y: DIN.back + 16 });
    return {
      floorY: fl, anchors: {
        seats: L.seats, plates, spots, centre: { x: 960, y: DIN.back + 18 },
        table: { x: (DIN.x0 + DIN.x1) / 2, y: DIN.front, w: DIN.x1 - DIN.x0, h: DIN.face, back: DIN.back },
        under: { x: 960, y: fl, w: DIN.x1 - DIN.x0 - 120, h: fl - DIN.front - DIN.face }, dog: { x: 960, y: 962 },
        lamp: { x: 960, y: 302 }, window: wn, near: L.near.map(c => ({ x: c.x, y: DIN.nearFloor, top: 694 })),
      },
    };
  };
  function farChair(g, P, s, F, o) {
    const x = s.x, top = 534, sy = DIN.seatY, w = 64, odd = s.i === 3 && o.mismatch !== false;
    g.save(); g.fillStyle = F.bg;
    if (odd) { // the odd one out: a round balloon back
      g.beginPath(); g.ellipse(x, top + 56, w + 2, 62, 0, 0, TAU); g.fill(); g.stroke();
      g.beginPath(); g.ellipse(x, top + 56, w - 22, 38, 0, 0, TAU); g.stroke();
      P.rrect(x - w + 4, top + 100, 14, sy - top - 100, 6, F.bg); P.rrect(x + w - 18, top + 100, 14, sy - top - 100, 6, F.bg);
    } else {
      P.rrect(x - w, top + 14, 16, sy - top - 14, 7, F.bg); P.rrect(x + w - 16, top + 14, 16, sy - top - 14, 7, F.bg);
      g.beginPath(); g.moveTo(x - w - 8, top + 40); g.quadraticCurveTo(x, top - 26, x + w + 8, top + 40); g.lineTo(x + w + 6, top + 62); g.quadraticCurveTo(x, top + 4, x - w - 6, top + 62); g.closePath(); g.fill(); g.stroke();
      for (const k of [-0.4, 0, 0.4]) P.line(x + k * w * 0.9, top + 30 - (k ? 0 : 8), x + k * w * 0.9, sy);
    }
    g.restore();
    // seat front, legs, and any booster cushions
    P.rrect(x - w - 6, sy, (w + 6) * 2, 16, 6, F.bg);
    P.line(x - w + 2, sy + 16, x - w + 8, DIN.floorY - 8); P.line(x + w - 2, sy + 16, x + w - 8, DIN.floorY - 8);
    P.line(x - w + 7, sy + 116, x + w - 7, sy + 116);
    if (s.boost > 0) {
      const n = s.boost > 50 ? 2 : 1, hh = s.boost / n;
      for (let i = 0; i < n; i++) { P.rrect(x - w + 6 - i * 4, sy - hh * (i + 1), (w - 6 + i * 4) * 2, hh, Math.min(16, hh / 2), F.bg); dot(g, x, sy - hh * (i + 0.5), 3, F.ink); }
    }
  }
  function nearChair(g, P, c, F) {
    // seen from behind, a little bigger (closer); posts and rails are bg-filled so they hide what is behind
    const x = c.x, fl = DIN.nearFloor, top = c.top || 694, w = 82, sy = 902;
    P.line(x - w + 18, sy + 18, x - w + 24, fl - 36); P.line(x + w - 18, sy + 18, x + w - 24, fl - 36); // far legs
    P.rrect(x - w - 4, sy, (w + 4) * 2, 20, 8, F.bg);
    for (const k of [-0.36, 0, 0.36]) P.rrect(x + k * w - 6, top + 40, 12, sy - top - 40, 6, F.bg);
    P.rrect(x - w, top + 10, 20, fl - top - 10, 9, F.bg); P.rrect(x + w - 20, top + 10, 20, fl - top - 10, 9, F.bg);
    g.fillStyle = F.bg; g.beginPath(); g.moveTo(x - w - 10, top + 30); g.quadraticCurveTo(x, top - 34, x + w + 10, top + 30); g.lineTo(x + w + 8, top + 58); g.quadraticCurveTo(x, top - 2, x - w - 8, top + 58); g.closePath(); g.fill(); g.stroke();
    P.rrect(x - w + 4, top + 176, (w - 4) * 2, 14, 6, F.bg);
  }
  const diningFront = function (g, o, F, P) {
    const L = diningLayout(o), b = DIN.back, f = DIN.front, fb = DIN.front + DIN.face;
    // near table legs
    for (const lx of [232, 1688]) P.rrect(lx - 14, fb - 6, 28, DIN.nearFloor - 64 - fb, 9, F.bg);
    // the slab: surface seen slightly from above, then the edge
    g.fillStyle = F.bg; g.beginPath(); g.moveTo(DIN.x0 + 12, b); g.lineTo(DIN.x1 - 12, b); g.lineTo(DIN.x1, f); g.lineTo(DIN.x1, fb); g.lineTo(DIN.x0, fb); g.lineTo(DIN.x0, f); g.closePath(); g.fill();
    P.poly([[DIN.x0 + 12, b], [DIN.x1 - 12, b], [DIN.x1, f], [DIN.x0, f]], true);
    P.rrect(DIN.x0, f, DIN.x1 - DIN.x0, DIN.face, 6);
    if (o.cloth) { // a short cloth over the edge
      const cy = fb + 46;
      g.fillStyle = col(o.cloth === true ? F.bg : o.cloth); g.beginPath(); g.moveTo(DIN.x0 - 6, f);
      g.lineTo(DIN.x1 + 6, f); g.lineTo(DIN.x1 + 10, cy);
      for (let x = DIN.x1 + 10; x > DIN.x0 - 10; x -= 64) g.quadraticCurveTo(x - 32, cy + 18, Math.max(DIN.x0 - 10, x - 64), cy);
      g.closePath(); g.fill(); g.stroke();
      g.strokeStyle = col(o.clothStripe, 'tomato'); P.line(DIN.x0 + 4, f + 20, DIN.x1 - 4, f + 20); g.strokeStyle = F.ink;
    }
    for (const c of L.near) nearChair(g, P, c, F);
  };

  // ------------------------------------------------------------------ TABLE FROM ABOVE (overhead cutaway)
  // Works in output px inside the box (x, y, w, h). Chairs first (backs peek out past the cloth), then the
  // cloth (bg- or colour-filled, so it hides the chair seats) with the tabletop edge inside it.
  function seatList(o, portrait) {
    if (Array.isArray(o.seats)) return o.seats.map(v => typeof v === 'string' ? { side: v, u: 0.5 } : v);
    const n = o.seats == null ? 4 : Math.max(1, o.seats | 0), long = portrait ? ['left', 'right'] : ['top', 'bottom'], ends = portrait ? ['top', 'bottom'] : ['left', 'right'];
    const nEnd = n >= 6 ? 2 : n === 5 ? 1 : 0, nLong = n - nEnd, a = Math.ceil(nLong / 2), b = nLong - a, out = [];
    const spread = (side, m) => { for (let i = 0; i < m; i++) out.push({ side, u: (i + 0.5) / m }); };
    spread(long[0], a); spread(long[1], b); for (let i = 0; i < nEnd; i++) out.push({ side: ends[i], u: 0.5 });
    return out;
  }
  function tableTop(g, opts) {
    const o = Object.assign({}, opts || {}), d = DEFAULTS.tableTop;
    const bx = o.x || 0, by = o.y || 0, bw = o.w || W, bh = o.h || H, k = o.scale || bh / H, t = o.t || 0;
    const bgc = col(o.bg, d.bg), ink = col(o.ink, d.ink), lw = o.lw != null ? o.lw : Math.max(1.15, 2.75 * k);
    const tw = o.tableW || bw - 2 * Math.max(0.17 * bw, 150 * k), th = o.tableH || bh - 2 * Math.max(0.13 * bh, 140 * k);
    const tx = bx + (bw - tw) / 2, ty = by + (bh - th) / 2, portrait = th > tw, cx = tx + tw / 2, cy = ty + th / 2;
    const drape = 24 * k, kp = k * (o.propScale || 0.88), R = 80 * kp;
    g.save();
    if (o.clip !== false) { g.beginPath(); g.rect(bx, by, bw, bh); g.clip(); }
    if (o.fill !== false) { g.fillStyle = bgc; g.fillRect(bx, by, bw, bh); }
    g.lineCap = 'round'; g.lineJoin = 'round'; g.lineWidth = lw; g.strokeStyle = ink;
    const P = mkPen(g, 303 + (o.seed || 0) * 7919, o.wobble);
    const IN = { top: [0, 1], bottom: [0, -1], left: [1, 0], right: [-1, 0] };
    const seats = seatList(o, portrait).map((st, i) => {
      const inn = IN[st.side] || IN.bottom, rt = [-inn[1], inn[0]], u = st.u == null ? 0.5 : st.u;
      const ex = st.side === 'left' ? tx : st.side === 'right' ? tx + tw : tx + tw * u, ey = st.side === 'top' ? ty : st.side === 'bottom' ? ty + th : ty + th * u;
      const at = (a, b) => ({ x: ex + inn[0] * (108 * kp + b) + rt[0] * a, y: ey + inn[1] * (108 * kp + b) + rt[1] * a });   // diner frame: a = to the diner's right, b = further in
      const rad = Math.atan2(inn[1], inn[0]);
      return { i, side: st.side, x: at(0, 0).x, y: at(0, 0).y, plate: at(0, 0), edge: { x: ex, y: ey }, hem: { x: ex - inn[0] * drape, y: ey - inn[1] * drape }, dir: { x: inn[0], y: inn[1] }, rad, deg: rad * 180 / Math.PI, rot: rad + Math.PI / 2,
        fork: at(-R - 26 * kp, 0), knife: at(R + 26 * kp, 0), napkin: at(-R - 26 * kp, 4 * kp), glass: at(56 * kp, R + 34 * kp), phone: at(R + 86 * kp, 4 * kp), chair: { x: ex - inn[0] * 70 * k, y: ey - inn[1] * 70 * k } };
    });
    // chairs, seen from above: seat mostly under the cloth, the back a curved bar beyond it
    for (const st of seats) {
      g.save(); g.translate(st.edge.x, st.edge.y); g.rotate(st.rot);
      const cw = 156 * k;
      P.rrect(-cw / 2, -10 * k, cw, 116 * k, 16 * k, bgc);
      g.fillStyle = bgc; g.beginPath(); g.moveTo(-cw / 2 - 8 * k, 108 * k); g.quadraticCurveTo(0, 138 * k, cw / 2 + 8 * k, 108 * k); g.lineTo(cw / 2 + 6 * k, 130 * k); g.quadraticCurveTo(0, 160 * k, -cw / 2 - 6 * k, 130 * k); g.closePath(); g.fill(); g.stroke();
      for (const sx of [-0.3, 0, 0.3]) P.line(sx * cw, 104 * k + Math.abs(sx) * -6 * k, sx * cw, 122 * k + (sx ? -4 * k : 4 * k) - Math.abs(sx) * 8 * k);
      g.restore();
    }
    // cloth: hem a drape beyond the table edge, corner folds, then the tabletop edge inside it
    const hx0 = tx - drape, hy0 = ty - drape, hx1 = tx + tw + drape, hy1 = ty + th + drape, cf = o.cloth ? col(o.cloth === true ? 'cream' : o.cloth) : bgc;
    g.fillStyle = cf; rr(g, hx0, hy0, hx1 - hx0, hy1 - hy0, 10 * k); g.fill();
    const wav = (x0, y0, x1, y1) => { const L = Math.hypot(x1 - x0, y1 - y0), n = Math.max(2, Math.round(L / (90 * k))); g.beginPath(); g.moveTo(x0, y0); for (let i = 1; i <= n; i++) { const u0 = (i - 0.5) / n, u1 = i / n, nx = -(y1 - y0) / L, ny = (x1 - x0) / L, b = (i % 2 ? 4 : -4) * k; g.quadraticCurveTo(x0 + (x1 - x0) * u0 + nx * b, y0 + (y1 - y0) * u0 + ny * b, x0 + (x1 - x0) * u1, y0 + (y1 - y0) * u1); } g.stroke(); };
    wav(hx0 + 10 * k, hy0, hx1 - 10 * k, hy0); wav(hx1, hy0 + 10 * k, hx1, hy1 - 10 * k); wav(hx1 - 10 * k, hy1, hx0 + 10 * k, hy1); wav(hx0, hy1 - 10 * k, hx0, hy0 + 10 * k);
    for (const [ax, ay, sx, sy] of [[hx0, hy0, 1, 1], [hx1, hy0, -1, 1], [hx1, hy1, -1, -1], [hx0, hy1, 1, -1]]) { g.beginPath(); g.moveTo(ax + sx * 10 * k, ay); g.quadraticCurveTo(ax, ay, ax, ay + sy * 10 * k); g.stroke(); P.line(ax + sx * 6 * k, ay + sy * 6 * k, ax + sx * (drape + 2 * k), ay + sy * (drape + 2 * k)); }
    P.rrect(tx, ty, tw, th, 16 * k);
    if (o.cloth && o.clothStripe !== false) { g.save(); g.strokeStyle = col(o.clothStripe, 'tomato'); g.lineWidth = lw * 1.4; rr(g, tx + 16 * k, ty + 16 * k, tw - 32 * k, th - 32 * k, 10 * k); g.stroke(); g.restore(); }
    g.restore();
    const centreRot = portrait ? Math.PI / 2 : 0, longV = portrait ? [0, 1] : [1, 0], longL = portrait ? th : tw;
    const anchors = { table: { x: cx, y: cy, w: tw, h: th }, centre: { x: cx, y: cy }, dish: { x: cx, y: cy }, centreRot, s: kp,
      bread: { x: cx + longV[0] * longL * 0.3, y: cy + longV[1] * longL * 0.3 }, extra: { x: cx - longV[0] * longL * 0.3, y: cy - longV[1] * longL * 0.3 }, seats };
    // optional: lay the table (and put phones out, face up or down)
    if (o.laid) {
      const r = rng(77 + (o.seed || 0)), foods = [['potato', 'potato', 'greens'], ['potato', 'greens', 'potato', 'peas'], ['greens', 'potato', null, 'potato'], ['potato', 'potato', 'potato', 'greens']];
      PROPS.dishTop(g, cx, cy, kp, { rot: centreRot, t: o.t });
      PROPS.breadBasketTop(g, anchors.bread.x, anchors.bread.y, kp, { rot: centreRot + 0.3 });
      for (const st of seats) {
        const j = (r() - 0.5) * 0.12;
        PROPS.napkinTop(g, st.napkin.x, st.napkin.y, kp, { rot: st.rot + j });
        PROPS.forkTop(g, st.fork.x, st.fork.y, kp, { rot: st.rot + j * 0.5 });
        PROPS.knifeTop(g, st.knife.x, st.knife.y, kp, { rot: st.rot - j * 0.5 });
        PROPS.plateTop(g, st.plate.x, st.plate.y, kp, { rot: st.rot + r() * 6, food: (o.food && o.food[st.i]) || foods[st.i % foods.length] });
        PROPS.glassTop(g, st.glass.x, st.glass.y, kp, { fill: 0.5 + r() * 0.3 });
        if (o.phones === 'up' || o.phones === 'down') PROPS.phoneTop(g, st.phone.x, st.phone.y, kp, { rot: st.rot + (r() - 0.5) * 0.5, face: o.phones, t: t + st.i * 0.25, seed: st.i });
      }
    }
    return { name: 'tableTop', anchors, bg: bgc, ink };
  }

  const places = {
    dining: makePlace('dining', { back: diningBack, front: diningFront }),
    train: makePlace('train', { back: trainBack, front: trainFront }),
    street: makePlace('street', { back: streetBack }),
    park: makePlace('park', { back: parkBack, front: parkFront }),
    kitchen: makePlace('kitchen', { back: kitchenBack, front: kitchenFront }),
    bedroom: makePlace('bedroom', { back: bedroomBack, front: bedroomFront }),
    office: makePlace('office', { back: officeBack, front: officeFront }),
    bar: makePlace('bar', { back: barBack, front: barFront }),
    busStop: makePlace('busStop', { back: busStopBack }),
    skyline: makePlace('skyline', { back: skylineBack }),
    horizon: makePlace('horizon', { back: horizonBack }),
  };

  function bg(g, c, x, y, w, h) {
    g.save();
    if (x == null) { g.setTransform(1, 0, 0, 1, 0, 0); x = 0; y = 0; w = g.canvas.width; h = g.canvas.height; }
    g.fillStyle = col(c, 'butter'); g.fillRect(x, y, w, h); g.restore();
  }

  // ------------------------------------------------------------------ PROPS
  function prop(g, x, y, s, o, fn) {
    o = o || {}; s = s || 1;
    g.save(); g.translate(x, y); if (o.rot) g.rotate(o.rot); g.scale(o.flip ? -s : s, s);
    g.lineCap = 'round'; g.lineJoin = 'round'; g.lineWidth = (o.lw || 2.5) / s; g.strokeStyle = col(o.ink, 'black');
    const a = fn(g, o, g.lineWidth) || {};
    g.restore();
    const m = new DOMMatrix().translate(x, y).rotate((o.rot || 0) * 180 / Math.PI).scale(o.flip ? -s : s, s);
    return mapAnchors(a, p => { const q = m.transformPoint(new DOMPoint(p.x, p.y)); const out = Object.assign({}, p, { x: q.x, y: q.y }); if (p.w != null) out.w = p.w * s; if (p.h != null) out.h = p.h * s; return out; });
  }
  const fillPath = (g, c, f) => { g.fillStyle = col(c); g.beginPath(); f(); g.fill(); };

  function phoneDefaultScreen(g, w, h, t) {
    g.fillStyle = C.sky; g.fillRect(0, 0, w, h);
    g.fillStyle = C.white; rr(g, 5, 10, 26, 11, 5.5); g.fill(); rr(g, 5, 46, 20, 11, 5.5); g.fill();
    g.fillStyle = C.pink; rr(g, w - 31, 28, 26, 11, 5.5); g.fill();
    const f = F12(t) % 3; for (let i = 0; i < 3; i++) dot(g, w - 26 + i * 8, h - 14, i === f ? 3.2 : 2.2, C.white);
  }
  const PROPS = {
    phone: (g, x, y, s, o) => prop(g, x, y, s, o, (g, o) => {
      g.fillStyle = col(o.colour, 'black'); rr(g, -24, -48, 48, 96, 10); g.fill();
      const sw = 40, sh = 82; g.save(); rr(g, -20, -41, sw, sh, 6); g.clip(); g.translate(-20, -41);
      (o.screen || phoneDefaultScreen)(g, sw, sh, o.t || 0); g.restore();
      g.fillStyle = col(o.colour, 'black'); rr(g, -7, -41, 14, 5, 2.5); g.fill();
      return { screen: { x: 0, y: 0, w: sw, h: sh }, grip: { x: 0, y: 30 } };
    }),
    coffee: (g, x, y, s, o) => prop(g, x, y, s, o, (g, o, lw) => {
      fillPath(g, col(o.colour, 'white'), () => { g.moveTo(-22, 0); g.lineTo(-29, -78); g.lineTo(29, -78); g.lineTo(22, 0); g.closePath(); });
      fillPath(g, col(o.sleeve, 'tomato'), () => { g.moveTo(-25.5, -26); g.lineTo(-28, -56); g.lineTo(28, -56); g.lineTo(25.5, -26); g.closePath(); });
      g.fillStyle = col(o.lid, 'white'); rr(g, -33, -90, 66, 12, 5); g.fill(); g.stroke(); rr(g, -25, -97, 50, 8, 3); g.fill(); g.stroke();
      seg(g, 22, -4, 28, -74);
      if (o.steam !== false) {
        const f = F12(o.t || 0); g.strokeStyle = col(o.steamColour, 'white'); g.lineWidth *= 1.2;
        for (let i = 0; i < 2; i++) { const ph = (f + i * 2) % 4, x0 = -10 + i * 18, y0 = -106 - ph * 6; g.beginPath(); g.moveTo(x0, y0); g.bezierCurveTo(x0 - 10, y0 - 12, x0 + 10, y0 - 20, x0, y0 - 34); g.stroke(); }
      }
      return { grip: { x: 0, y: -40 }, lid: { x: 0, y: -97 } };
    }),
    skateboard: (g, x, y, s, o) => prop(g, x, y, s, o, (g, o) => {
      const deck = col(o.deck, 'tomato');
      for (const wx of [-92, 92]) { fillPath(g, C.black, () => { g.moveTo(wx - 18, -30); g.lineTo(wx + 18, -30); g.lineTo(wx + 8, -18); g.lineTo(wx - 8, -18); g.closePath(); }); dot(g, wx, -15, 15, col(o.wheels, 'cream')); dot(g, wx, -15, 4, C.black); }
      g.fillStyle = deck; g.beginPath();
      g.moveTo(-120, -44); g.lineTo(120, -44); g.quadraticCurveTo(150, -46, 166, -68); g.lineTo(172, -62); g.quadraticCurveTo(156, -32, 120, -30);
      g.lineTo(-120, -30); g.quadraticCurveTo(-156, -32, -172, -62); g.lineTo(-166, -68); g.quadraticCurveTo(-150, -46, -120, -44); g.fill();
      g.strokeStyle = col(o.stripe, 'butter'); g.lineWidth *= 1.4; seg(g, -110, -37, 110, -37);
      g.strokeStyle = C.black; g.lineWidth /= 1.4; g.beginPath(); g.moveTo(-166, -68); g.quadraticCurveTo(-150, -46, -120, -44); g.lineTo(120, -44); g.quadraticCurveTo(150, -46, 166, -68); g.stroke();
      return { footBack: { x: -80, y: -44 }, footFront: { x: 70, y: -44 }, tail: { x: -168, y: -64 } };
    }),
    guitar: (g, x, y, s, o) => prop(g, x, y, s, o, (g, o) => {
      const body = col(o.colour, 'tangerine');
      g.fillStyle = C.black; rr(g, -11, -300, 22, 250, 4); g.fill(); rr(g, -17, -352, 34, 58, [12, 12, 6, 6]); g.fill();
      for (let i = 0; i < 3; i++) { dot(g, -21, -340 + i * 16, 4, C.white); dot(g, 21, -340 + i * 16, 4, C.white); }
      g.strokeStyle = C.white; g.lineWidth *= 0.7; for (let i = 0; i < 5; i++) seg(g, -10, -280 + i * 40, 10, -280 + i * 40); g.lineWidth /= 0.7;
      g.fillStyle = body; g.beginPath(); g.ellipse(0, 50, 84, 80, 0, 0, TAU); g.ellipse(0, -46, 62, 58, 0, 0, TAU); g.fill();
      g.fillStyle = body; g.fillRect(-56, -40, 112, 80);
      dot(g, 0, -14, 24, C.black);
      g.fillStyle = C.black; rr(g, -26, 70, 52, 12, 5); g.fill();
      g.strokeStyle = C.cream; g.lineWidth *= 0.6; seg(g, -4, 76, -4, -330); seg(g, 4, 76, 4, -330); g.lineWidth /= 0.6;
      g.strokeStyle = C.black; g.beginPath(); g.ellipse(0, 50, 84, 80, 0, 0.15 * Math.PI, 0.85 * Math.PI); g.stroke();
      return { neck: { x: 0, y: -220 }, strum: { x: 0, y: 20 }, strap: { x: 0, y: 128 } };
    }),
    plant: (g, x, y, s, o) => prop(g, x, y, s, o, (g, o) => {
      const sway = o.t != null && o.sway !== false ? Math.sin(F12(o.t) * 0.7) * 0.04 : 0;
      const leaves = [[-70, -200, -0.7, 'bottle'], [60, -230, 0.5, 'olive'], [-10, -270, -0.05, 'bottle'], [92, -150, 1.0, 'bottle'], [-96, -130, -1.1, 'olive']];
      g.save(); g.translate(0, -90); g.rotate(sway); g.translate(0, 90);
      for (const [lx, ly, a, c] of leaves) {
        g.strokeStyle = C.black; g.beginPath(); g.moveTo(0, -90); g.quadraticCurveTo(lx * 0.3, ly * 0.6, lx, ly + 30); g.stroke();
        g.save(); g.translate(lx, ly); g.rotate(a); g.fillStyle = col(c); g.beginPath(); g.moveTo(0, 52); g.bezierCurveTo(-48, 30, -40, -40, 0, -58); g.bezierCurveTo(40, -40, 48, 30, 0, 52); g.fill();
        g.strokeStyle = C.black; g.lineWidth *= 0.8; g.beginPath(); g.moveTo(0, 40); g.quadraticCurveTo(4, 0, 0, -40); g.stroke(); g.restore();
      }
      g.restore();
      const pot = col(o.colour, 'tomato');
      fillPath(g, pot, () => { g.moveTo(-40, 0); g.lineTo(-50, -76); g.lineTo(50, -76); g.lineTo(40, 0); g.closePath(); });
      g.fillStyle = pot; rr(g, -56, -96, 112, 24, 6); g.fill();
      g.strokeStyle = C.black; seg(g, -50, -72, 50, -72);
      return { top: { x: 0, y: -96 } };
    }),
    tote: (g, x, y, s, o) => prop(g, x, y, s, o, (g, o) => {
      const c = col(o.colour, 'butter');
      g.strokeStyle = c; g.lineWidth *= 3;
      g.beginPath(); g.moveTo(-40, 80); g.bezierCurveTo(-46, -10, 22, -10, 24, 80); g.stroke();
      g.beginPath(); g.moveTo(-24, 80); g.bezierCurveTo(-22, -6, 46, -10, 40, 80); g.stroke();
      g.lineWidth /= 3;
      g.fillStyle = c; g.beginPath(); g.moveTo(-64, 74); g.lineTo(64, 74); g.lineTo(70, 230); g.lineTo(-70, 230); g.closePath(); g.fill();
      if (o.print !== false) { const p = col(o.print, 'violet'); heartPath(g, 0, 150, 34); g.fillStyle = p; g.fill(); }
      g.strokeStyle = C.black; seg(g, -64, 74, 64, 74); g.beginPath(); g.moveTo(40, 100); g.quadraticCurveTo(52, 160, 44, 222); g.stroke();
      return { handle: { x: 0, y: 0 }, bottom: { x: 0, y: 230 } };
    }),
    sunglasses: (g, x, y, s, o) => prop(g, x, y, s, o, (g, o) => {
      const fr = col(o.colour, 'black'), lens = col(o.lens, 'black');
      for (const sx of [-1, 1]) {
        g.fillStyle = fr; rr(g, sx > 0 ? 6 : -54, -18, 48, 36, [8, 8, 18, 18]); g.fill();
        g.fillStyle = lens; rr(g, sx > 0 ? 10 : -50, -14, 40, 28, [5, 5, 14, 14]); g.fill();
        g.strokeStyle = C.white; g.lineWidth *= 1.1; seg(g, sx * 18 - 6, -6, sx * 18 + 2, -12 + 2); g.lineWidth /= 1.1;
      }
      g.strokeStyle = fr; g.lineWidth *= 2; g.beginPath(); g.moveTo(-8, -8); g.quadraticCurveTo(0, -16, 8, -8); g.stroke(); seg(g, -54, -14, -62, -12); seg(g, 54, -14, 62, -12);
      return { bridge: { x: 0, y: -10 } };
    }),
    bicycle: (g, x, y, s, o) => prop(g, x, y, s, o, (g, o, lw) => {
      const fc = col(o.colour, 'tomato'), rot = o.ride ? F12(o.t || 0) * 0.55 : 0;
      const Rw = [-175, -108], Fw = [175, -108], B = [-15, -100], S = [-55, -270], Hd = [118, -280];
      for (const [cx, cy] of [Rw, Fw]) {
        g.strokeStyle = C.black; g.lineWidth = lw * 3.4; g.beginPath(); g.arc(cx, cy, 104, 0, TAU); g.stroke();
        g.lineWidth = lw * 0.6; for (let i = 0; i < 8; i++) { const a = rot + i * Math.PI / 8; seg(g, cx - Math.cos(a) * 100, cy - Math.sin(a) * 100, cx + Math.cos(a) * 100, cy + Math.sin(a) * 100); }
        dot(g, cx, cy, 8, C.black);
      }
      g.lineWidth = lw * 4.5; g.strokeStyle = fc;
      const tube = (a, b) => seg(g, a[0], a[1], b[0], b[1]);
      tube(Rw, B); tube(Rw, S); tube(S, B); tube(S, [Hd[0] - 6, Hd[1] + 14]); tube(Hd, B); tube(Hd, Fw);
      g.lineWidth = lw * 1.4; g.strokeStyle = C.black; seg(g, S[0], S[1], S[0] - 10, S[1] - 36); seg(g, Hd[0], Hd[1], Hd[0] - 10, Hd[1] - 44);
      g.beginPath(); g.moveTo(Hd[0] - 10, Hd[1] - 44); g.quadraticCurveTo(Hd[0] - 40, Hd[1] - 54, Hd[0] - 60, Hd[1] - 40); g.stroke();
      g.fillStyle = C.black; g.beginPath(); g.ellipse(S[0] - 14, S[1] - 40, 30, 9, -0.05, 0, TAU); g.fill();
      g.lineWidth = lw; g.beginPath(); g.arc(B[0], B[1], 20, 0, TAU); g.stroke();
      const ca = rot * 0.5; seg(g, B[0], B[1], B[0] + Math.cos(ca) * 40, B[1] + Math.sin(ca) * 40); seg(g, B[0], B[1], B[0] - Math.cos(ca) * 40, B[1] - Math.sin(ca) * 40);
      g.lineWidth = lw * 2.4; seg(g, B[0] + Math.cos(ca) * 40 - 12, B[1] + Math.sin(ca) * 40, B[0] + Math.cos(ca) * 40 + 12, B[1] + Math.sin(ca) * 40);
      if (o.basket) { g.fillStyle = col(o.basket, 'tangerine'); rr(g, 130, -300, 90, 60, 8); g.fill(); g.lineWidth = lw; seg(g, 150, -300, 150, -240); seg(g, 175, -300, 175, -240); seg(g, 200, -300, 200, -240); }
      return { seat: { x: S[0] - 14, y: S[1] - 46 }, bars: { x: Hd[0] - 60, y: Hd[1] - 40 }, pedal: { x: B[0], y: B[1] }, ground: { x: 0, y: 0 } };
    }),
    scooter: (g, x, y, s, o) => prop(g, x, y, s, o, (g, o, lw) => {
      const bc = col(o.colour, 'sky'), trim = col(o.trim, 'white');
      for (const wx of [-170, 160]) { dot(g, wx, -44, 44, C.black); dot(g, wx, -44, 17, C.cream); }
      g.fillStyle = bc;
      // rear cowl, floorboard, leg shield, front fender
      g.beginPath(); g.moveTo(-258, -64); g.bezierCurveTo(-262, -150, -210, -206, -120, -206); g.bezierCurveTo(-60, -206, -30, -170, -34, -120);
      g.lineTo(-40, -86); g.lineTo(70, -86); g.bezierCurveTo(96, -150, 112, -250, 112, -330); g.lineTo(150, -330);
      g.bezierCurveTo(150, -230, 150, -140, 136, -70); g.lineTo(-90, -64); g.bezierCurveTo(-110, -100, -200, -110, -222, -60); g.closePath(); g.fill();
      g.beginPath(); g.moveTo(104, -44); g.bezierCurveTo(110, -112, 210, -112, 216, -44); g.lineTo(200, -44); g.bezierCurveTo(194, -90, 126, -90, 120, -44); g.closePath(); g.fill();
      g.fillStyle = bc; rr(g, 96, -356, 92, 30, 14); g.fill();
      g.fillStyle = trim; rr(g, -244, -96, 150, 12, 6); g.fill();
      g.fillStyle = C.black; rr(g, -222, -232, 170, 30, 15); g.fill();
      g.strokeStyle = C.black; g.lineWidth = lw;
      g.beginPath(); g.moveTo(-34, -120); g.lineTo(-40, -86); g.lineTo(70, -86); g.stroke();
      g.lineWidth = lw * 1.8; seg(g, 100, -346, 66, -360); g.lineWidth = lw;
      dot(g, 192, -341, 15, C.white); g.beginPath(); g.arc(192, -341, 15, 0, TAU); g.stroke();
      seg(g, 120, -356, 112, -392); g.beginPath(); g.ellipse(112, -400, 9, 7, 0, 0, TAU); g.stroke();
      return { seat: { x: -137, y: -232 }, bars: { x: 70, y: -358 }, foot: { x: 15, y: -86 } };
    }),
    chair: (g, x, y, s, o) => prop(g, x, y, s, o, (g, o, lw) => {
      const c = col(o.colour, 'butter');
      g.strokeStyle = C.black; g.lineWidth = lw * 1.6;
      seg(g, -80, -222, -116, 0); seg(g, 80, -222, 116, 0); seg(g, -50, -222, -36, -10); seg(g, 50, -222, 40, -12);
      g.fillStyle = c; g.beginPath(); g.moveTo(-110, -232); g.quadraticCurveTo(-140, -330, -128, -460); g.quadraticCurveTo(-90, -480, -70, -450); g.quadraticCurveTo(-82, -330, -60, -250); g.closePath(); g.fill();
      rr(g, -120, -246, 240, 30, 15); g.fill();
      g.lineWidth = lw; g.beginPath(); g.moveTo(-104, -216); g.lineTo(110, -216); g.stroke();
      return { seat: { x: 0, y: -246 }, back: { x: -105, y: -420 } };
    }),
    sofa: (g, x, y, s, o) => prop(g, x, y, s, o, (g, o, lw) => {
      const c = col(o.colour, 'violet');
      g.fillStyle = C.black; for (const lx of [-270, 270]) { g.beginPath(); g.moveTo(lx - 10, -60); g.lineTo(lx + 10, -60); g.lineTo(lx + (lx < 0 ? -2 : 6), 0); g.lineTo(lx + (lx < 0 ? -10 : -2), 0); g.closePath(); g.fill(); }
      g.fillStyle = c; rr(g, -270, -400, 540, 190, 56); g.fill(); rr(g, -300, -250, 600, 190, 34); g.fill();
      rr(g, -340, -330, 110, 270, 52); g.fill(); rr(g, 230, -330, 110, 270, 52); g.fill();
      g.strokeStyle = C.black;
      g.beginPath(); g.moveTo(-230, -250); g.lineTo(230, -250); g.moveTo(0, -250); g.lineTo(0, -168); g.moveTo(-230, -168); g.lineTo(230, -168); g.stroke();
      g.beginPath(); g.moveTo(-234, -300); g.quadraticCurveTo(-226, -200, -234, -96); g.moveTo(234, -300); g.quadraticCurveTo(226, -200, 234, -96); g.stroke();
      g.beginPath(); g.moveTo(-60, -380); g.quadraticCurveTo(-40, -360, -50, -340); g.stroke();
      return { seats: [{ x: -115, y: -250 }, { x: 115, y: -250 }], back: { x: 0, y: -390 }, armL: { x: -285, y: -330 }, armR: { x: 285, y: -330 } };
    }),
    tv: (g, x, y, s, o) => prop(g, x, y, s, o, (g, o, lw) => {
      const c = col(o.colour, 'tangerine');
      g.strokeStyle = C.black; g.lineWidth = lw * 1.4; seg(g, -110, -200, -130, 0); seg(g, 110, -200, 130, 0); seg(g, -10, -440, -70, -540); seg(g, 10, -440, 80, -520);
      dot(g, -70, -540, 8, C.black); dot(g, 80, -520, 8, C.black); g.lineWidth = lw;
      g.fillStyle = c; rr(g, -160, -444, 320, 248, 44); g.fill();
      const sx = -134, sy = -420, sw = 200, sh = 196;
      g.save(); rr(g, sx, sy, sw, sh, 34); g.clip(); g.translate(sx, sy);
      if (o.screen) o.screen(g, sw, sh, o.t || 0); else { g.fillStyle = C.black; g.fillRect(0, 0, sw, sh); g.strokeStyle = C.white; g.lineWidth = lw * 1.2; seg(g, 26, 40, 54, 22); seg(g, 26, 66, 80, 30); }
      g.restore();
      g.strokeStyle = C.black; g.lineWidth = lw; for (const ky of [-390, -340]) { g.beginPath(); g.arc(110, ky, 14, 0, TAU); g.stroke(); seg(g, 110, ky, 110 + 9, ky - 9); }
      for (let i = 0; i < 4; i++) seg(g, 94, -296 + i * 18, 128, -296 + i * 18);
      return { screen: { x: sx + sw / 2, y: sy + sh / 2, w: sw, h: sh }, top: { x: 0, y: -444 } };
    }),
    laptop: (g, x, y, s, o) => prop(g, x, y, s, o, (g, o, lw) => {
      const c = col(o.colour, 'white');
      if (o.view === 'front') {
        g.fillStyle = C.black; rr(g, -150, -212, 300, 196, 12); g.fill();
        g.save(); rr(g, -138, -200, 276, 172, 6); g.clip(); g.translate(-138, -200);
        if (o.screen) o.screen(g, 276, 172, o.t || 0); else { g.fillStyle = C.violet; g.fillRect(0, 0, 276, 172); g.fillStyle = C.white; rr(g, 20, 24, 120, 16, 8); g.fill(); rr(g, 20, 52, 180, 16, 8); g.fill(); g.fillStyle = C.butter; rr(g, 20, 80, 90, 16, 8); g.fill(); }
        g.restore();
        g.fillStyle = c; g.beginPath(); g.moveTo(-170, 0); g.lineTo(170, 0); g.lineTo(156, -16); g.lineTo(-156, -16); g.closePath(); g.fill(); g.stroke();
      } else {
        g.fillStyle = c; rr(g, -150, -212, 300, 200, 14); g.fill();
        dot(g, 0, -116, 20, col(o.sticker, 'tomato')); g.fillStyle = col(o.sticker2, 'sky'); rr(g, -110, -180, 50, 26, 13); g.fill();
        g.fillStyle = C.black; rr(g, -170, -12, 340, 12, 6); g.fill();
      }
      return { screen: { x: 0, y: -114, w: 276, h: 172 }, keys: { x: 0, y: -8 } };
    }),
    burger: (g, x, y, s, o) => prop(g, x, y, s, o, (g, o, lw) => {
      g.fillStyle = C.tangerine; rr(g, -58, -24, 116, 24, [4, 4, 14, 14]); g.fill();
      g.fillStyle = C.black; rr(g, -62, -42, 124, 20, 10); g.fill();
      g.fillStyle = C.butter; g.beginPath(); g.moveTo(-60, -46); g.lineTo(60, -46); g.lineTo(54, -30); g.lineTo(40, -40); g.lineTo(20, -24); g.lineTo(6, -40); g.lineTo(-30, -40); g.lineTo(-40, -26); g.lineTo(-50, -40); g.closePath(); g.fill();
      g.fillStyle = C.tomato; rr(g, -56, -56, 112, 11, 5); g.fill();
      g.fillStyle = C.olive; g.beginPath(); g.moveTo(-66, -58); for (let i = 0; i <= 8; i++) g.quadraticCurveTo(-66 + i * 16.5 - 8, -50 + (i % 2 ? 6 : -2), -66 + i * 16.5, -58); g.lineTo(66, -66); g.lineTo(-66, -66); g.closePath(); g.fill();
      g.fillStyle = C.tangerine; g.beginPath(); g.moveTo(-62, -64); g.bezierCurveTo(-62, -128, 62, -128, 62, -64); g.closePath(); g.fill();
      g.strokeStyle = C.black; seg(g, -60, -64, 60, -64);
      for (const [sx, sy, a] of [[-26, -100, 0.4], [4, -108, -0.2], [30, -96, 0.6], [-8, -86, 0.1], [-40, -80, -0.3]]) { g.fillStyle = C.cream; g.beginPath(); g.ellipse(sx, sy, 5, 2.6, a, 0, TAU); g.fill(); }
      return { top: { x: 0, y: -112 }, grip: { x: 0, y: -50 } };
    }),
    noodles: (g, x, y, s, o) => prop(g, x, y, s, o, (g, o, lw) => {
      g.fillStyle = C.butter; g.beginPath(); g.ellipse(0, -86, 82, 26, 0, Math.PI, 0); g.fill();
      g.strokeStyle = C.tangerine; for (let i = 0; i < 5; i++) { g.beginPath(); g.moveTo(-60 + i * 26, -86); g.bezierCurveTo(-70 + i * 26, -106, -40 + i * 26, -112, -48 + i * 26, -94); g.stroke(); }
      g.strokeStyle = C.black; g.lineWidth = lw * 1.8; seg(g, 20, -90, 92, -196); seg(g, 34, -88, 112, -186); g.lineWidth = lw;
      const bc = col(o.colour, 'tomato');
      g.fillStyle = bc; g.beginPath(); g.moveTo(-90, -86); g.bezierCurveTo(-86, -10, 86, -10, 90, -86); g.closePath(); g.fill();
      g.fillStyle = bc; rr(g, -30, -16, 60, 16, 4); g.fill();
      g.strokeStyle = C.white; g.lineWidth = lw * 1.6; g.beginPath(); g.moveTo(-74, -58); for (let i = 1; i <= 6; i++) g.quadraticCurveTo(-74 + i * 24.6 - 12, i % 2 ? -66 : -50, -74 + i * 24.6, -58); g.stroke();
      g.strokeStyle = C.black; g.lineWidth = lw; seg(g, -92, -86, 92, -86);
      if (o.steam !== false) { const f = F12(o.t || 0); g.strokeStyle = C.white; for (let i = 0; i < 3; i++) { const ph = (f + i) % 3, x0 = -36 + i * 30, y0 = -122 - ph * 6; g.beginPath(); g.moveTo(x0, y0); g.bezierCurveTo(x0 - 10, y0 - 12, x0 + 10, y0 - 22, x0, y0 - 36); g.stroke(); } }
      return { rim: { x: 0, y: -86 }, chopsticks: { x: 100, y: -190 } };
    }),
    balloons: (g, x, y, s, o) => prop(g, x, y, s, o, (g, o, lw) => {
      const cs = (o.colours || ['tomato', 'butter', 'violet', 'pink', 'sky']).map(c => col(c)), n = o.n || 5, f = F12(o.t || 0);
      const pos = [[-70, -300], [40, -350], [96, -250], [-10, -230], [-110, -210], [130, -380], [-80, -410]];
      const tops = [];
      for (let i = 0; i < n; i++) {
        const [bx0, by] = pos[i % pos.length], bx = bx0 + Math.sin(f * 0.6 + i * 1.3) * 6;
        g.strokeStyle = C.black; g.lineWidth = lw * 0.8; g.beginPath(); g.moveTo(0, 0); g.quadraticCurveTo(bx * 0.2 + 10, by * 0.5, bx, by + 58); g.stroke();
        tops.push([bx, by, cs[i % cs.length]]);
      }
      for (const [bx, by, c] of tops) {
        g.fillStyle = c; g.beginPath(); g.ellipse(bx, by, 46, 56, 0, 0, TAU); g.fill();
        g.beginPath(); g.moveTo(bx, by + 52); g.lineTo(bx - 8, by + 64); g.lineTo(bx + 8, by + 64); g.closePath(); g.fill();
        g.strokeStyle = C.white; g.lineWidth = lw * 1.3; g.beginPath(); g.arc(bx, by, 34, Math.PI * 1.15, Math.PI * 1.4); g.stroke();
      }
      return { hand: { x: 0, y: 0 } };
    }),

    // ---- the table (side-on, slightly from above; origin = bottom centre where it sits, unless noted)
    plate: (g, x, y, s, o) => prop(g, x, y, s, o, (g, o, lw) => {
      plateShape(g, 0, 0, 70, col(o.colour, 'white'), col(o.rim, null));
      const items = foodList(o), slots = [-28, 6, 38, -50, 24], out = [], potatoes = [];
      // draw back to front: greens and carrots first, potatoes over them
      const order = items.map((k, i) => [k, i]).filter(d => d[0]).sort((a, b) => (a[0] === 'potato') - (b[0] === 'potato'));
      for (const [k, i] of order) {
        const fx2 = slots[i % slots.length], fy = -14;
        if (k === 'potato') { roastPotato(g, fx2, fy, 19, 31 + i * 7); potatoes[i] = { x: fx2, y: fy - 17 }; }
        else if (k === 'greens') broccoli(g, fx2, fy, 17, lw, 5 + i);
        else if (k === 'peas') for (let j = 0; j < 5; j++) { dot(g, fx2 - 14 + j * 7, fy - 4 - (j % 2) * 6, 5.5, C.olive); g.beginPath(); g.arc(fx2 - 14 + j * 7, fy - 4 - (j % 2) * 6, 5.5, 0, TAU); g.stroke(); }
        else if (k === 'carrot') for (let j = 0; j < 2; j++) { g.save(); g.translate(fx2 + j * 10, fy - 6 - j * 4); g.rotate(-0.35 + j * 0.5); g.fillStyle = C.tangerine; rr(g, -18, -5, 36, 10, 5); g.fill(); g.stroke(); g.restore(); }
        out[i] = { x: fx2, y: fy - 12, kind: k };
      }
      return { top: { x: 0, y: -14 }, rim: { x: 0, y: -12, w: 140 }, food: out.filter(Boolean), potatoes: potatoes.filter(Boolean) };
    }),
    potato: (g, x, y, s, o) => prop(g, x, y, s, o, (g, o) => { roastPotato(g, 0, 18, 19, o.seed || 3); return { top: { x: 0, y: -16 } }; }),
    roastDish: (g, x, y, s, o) => prop(g, x, y, s, o, (g, o, lw) => {
      const dc = col(o.colour, 'tomato');
      // food first, then the dish front hides its bottom
      if (o.kind === 'loaf') {
        g.fillStyle = col(o.food, 'peach'); rr(g, -82, -116, 164, 70, 22); g.fill(); g.stroke();
        for (const sx of [-40, 0, 40]) seg(g, sx, -112, sx - 4, -52);
      } else { // a roast bird: body, two drumsticks with paper frills
        for (const [dx2, dy2, a] of [[52, -84, -0.5], [70, -66, -0.15]]) {
          g.save(); g.translate(dx2, dy2); g.rotate(a);
          g.fillStyle = C.peach; g.beginPath(); g.ellipse(14, 0, 30, 17, 0, 0, TAU); g.fill(); g.stroke();
          g.fillStyle = C.white; rr(g, 40, -6, 18, 12, 4); g.fill(); g.stroke();
          for (let j = 0; j < 3; j++) seg(g, 58, -5 + j * 5, 66, -7 + j * 6);
          g.restore();
        }
        g.fillStyle = C.peach; g.beginPath(); g.moveTo(-90, -52); g.bezierCurveTo(-98, -132, 40, -150, 74, -84); g.bezierCurveTo(84, -64, 70, -52, 60, -52); g.closePath(); g.fill(); g.stroke();
        g.save(); g.beginPath(); g.moveTo(-90, -52); g.bezierCurveTo(-98, -132, 40, -150, 74, -84); g.bezierCurveTo(84, -64, 70, -52, 60, -52); g.closePath(); g.clip();
        g.fillStyle = C.tangerine; g.beginPath(); g.ellipse(-10, -138, 90, 36, 0, 0, TAU); g.fill(); g.restore();
        g.beginPath(); g.moveTo(-90, -52); g.bezierCurveTo(-98, -132, 40, -150, 74, -84); g.stroke();
        g.strokeStyle = C.white; g.lineWidth = lw * 1.3; g.beginPath(); g.arc(-30, -96, 26, Math.PI * 1.1, Math.PI * 1.4); g.stroke(); g.strokeStyle = col(o.ink, 'black'); g.lineWidth = lw;
      }
      for (const [px, i] of [[-104, 0], [100, 1], [-70, 2]]) roastPotato(g, px, -46, 16, 11 + i * 5);
      // the dish: rim ellipse, body, handles
      g.fillStyle = dc; g.beginPath(); g.moveTo(-132, -54); g.lineTo(132, -54); g.bezierCurveTo(128, -6, 110, 0, 90, 0); g.lineTo(-90, 0); g.bezierCurveTo(-110, 0, -128, -6, -132, -54); g.closePath(); g.fill(); g.stroke();
      g.fillStyle = dc; rr(g, -140, -62, 280, 14, 7); g.fill(); g.stroke();
      for (const sx of [-1, 1]) { g.beginPath(); g.moveTo(sx * 136, -44); g.quadraticCurveTo(sx * 168, -44, sx * 160, -22); g.lineTo(sx * 128, -22); g.stroke(); }
      g.strokeStyle = C.white; g.lineWidth = lw * 1.3; seg(g, -100, -36, -60, -36); g.lineWidth = lw;
      steam(g, o, [-30, 10, 50], -150);
      return { top: { x: 0, y: -140 }, rim: { x: 0, y: -62, w: 280 }, handles: [{ x: -160, y: -34 }, { x: 160, y: -34 }] };
    }),
    potatoBowl: (g, x, y, s, o) => prop(g, x, y, s, o, (g, o, lw) => {
      const n = o.n == null ? 5 : o.n, pos = [[-44, -62], [44, -62], [0, -64], [-22, -88], [22, -90], [0, -110]], potatoes = [];
      for (let i = 0; i < Math.min(n, pos.length); i++) { roastPotato(g, pos[i][0], pos[i][1], 21, 51 + i * 9); potatoes.push({ x: pos[i][0], y: pos[i][1] - 18 }); }
      if (o.spoon !== false) { g.fillStyle = C.white; g.save(); g.translate(70, -96); g.rotate(0.5); rr(g, -5, -40, 10, 56, 5); g.fill(); g.stroke(); g.restore(); }
      g.fillStyle = col(o.colour, 'pink'); g.beginPath(); g.moveTo(-84, -64); g.lineTo(84, -64); g.bezierCurveTo(80, -14, 50, -6, 30, -6); g.lineTo(-30, -6); g.bezierCurveTo(-50, -6, -80, -14, -84, -64); g.closePath(); g.fill(); g.stroke();
      g.fillStyle = col(o.colour, 'pink'); rr(g, -26, -8, 52, 8, 3); g.fill(); g.stroke();
      g.strokeStyle = col(o.band, 'white'); g.lineWidth = lw * 1.5; g.beginPath(); g.moveTo(-78, -48); g.quadraticCurveTo(0, -38, 78, -48); g.stroke(); g.lineWidth = lw;
      g.strokeStyle = col(o.ink, 'black'); seg(g, -86, -64, 86, -64);
      steam(g, o, [-24, 16], -124);
      return { top: { x: 0, y: -112 }, rim: { x: 0, y: -64, w: 168 }, potatoes };
    }),
    fruitBowl: (g, x, y, s, o) => prop(g, x, y, s, o, (g, o, lw) => {
      // fruit (back to front), then the bowl hides their bottoms
      g.fillStyle = C.butter; g.beginPath(); g.moveTo(-96, -96); g.bezierCurveTo(-60, -150, 40, -152, 84, -108); g.lineTo(76, -98); g.bezierCurveTo(30, -130, -50, -126, -86, -88); g.closePath(); g.fill(); g.stroke(); // banana
      seg(g, 84, -108, 92, -112);
      for (const [fx2, fy, r, c] of [[44, -92, 30, 'tangerine'], [-46, -88, 30, 'tomato'], [6, -104, 32, 'olive']]) {
        dot(g, fx2, fy, r, col(c)); g.beginPath(); g.arc(fx2, fy, r, 0, TAU); g.stroke();
        seg(g, fx2 + 2, fy - r, fx2 + 6, fy - r - 12);
        g.strokeStyle = C.white; g.lineWidth = lw * 1.3; g.beginPath(); g.arc(fx2, fy, r * 0.66, Math.PI * 1.1, Math.PI * 1.4); g.stroke(); g.strokeStyle = col(o.ink, 'black'); g.lineWidth = lw;
      }
      for (const [gx, gy] of [[-86, -76], [-76, -62], [-92, -60], [-82, -48]]) { dot(g, gx, gy, 9, C.violet); g.beginPath(); g.arc(gx, gy, 9, 0, TAU); g.stroke(); }
      let phoneA = null;
      if (o.phone) { // face down on top of the fruit: back up, camera bump showing
        g.save(); g.translate(-4, -128); g.rotate(o.phoneRot == null ? -0.2 : o.phoneRot);
        const pc = col(o.phone === true ? 'black' : o.phone, 'black');
        g.fillStyle = pc; rr(g, -54, -11, 108, 22, 8); g.fill(); g.stroke();
        g.fillStyle = C.white; rr(g, -50, -3, 100, 4, 2); g.fill();
        g.fillStyle = pc; rr(g, -40, -21, 30, 12, 5); g.fill(); g.stroke(); dot(g, -31, -15, 3, C.white); dot(g, -19, -15, 3, C.white);
        g.restore(); phoneA = { x: -4, y: -128 };
      }
      const bc = col(o.colour, 'violet');
      g.fillStyle = bc; g.beginPath(); g.moveTo(-118, -70); g.lineTo(118, -70); g.bezierCurveTo(112, -26, 60, -18, 30, -18); g.lineTo(-30, -18); g.bezierCurveTo(-60, -18, -112, -26, -118, -70); g.closePath(); g.fill(); g.stroke();
      g.beginPath(); g.moveTo(-14, -18); g.lineTo(-12, -8); g.lineTo(-40, 0); g.lineTo(40, 0); g.lineTo(12, -8); g.lineTo(14, -18); g.closePath(); g.fill(); g.stroke();
      g.fillStyle = bc; rr(g, -124, -76, 248, 12, 6); g.fill(); g.stroke();
      g.strokeStyle = col(o.band, 'white'); g.lineWidth = lw * 1.4; for (const bx2 of [-70, -30, 10, 50]) { g.beginPath(); g.arc(bx2 + 10, -52, 10, 0.2, Math.PI - 0.2); g.stroke(); } g.lineWidth = lw;
      return { drop: { x: 0, y: -126 }, rim: { x: 0, y: -76, w: 248 }, phone: phoneA, top: { x: 0, y: -150 } };
    }),
    glass: (g, x, y, s, o) => prop(g, x, y, s, o, (g, o, lw) => {
      const lvl = o.fill == null ? 0.6 : o.fill, drink = col(o.drink, 'white');
      if (o.kind === 'wine') {
        const top = -128, bot = -60;
        if (lvl > 0) { g.save(); g.beginPath(); g.moveTo(-30, top); g.bezierCurveTo(-32, -70, 32, -70, 30, top); g.closePath(); g.clip(); g.fillStyle = drink; g.fillRect(-40, top + (bot - top) * (1 - lvl), 80, 200); g.restore(); }
        g.beginPath(); g.moveTo(-30, top); g.bezierCurveTo(-32, -70, 32, -70, 30, top); g.stroke(); seg(g, -30, top, 30, top);
        seg(g, -3, -66, -3, -6); seg(g, 3, -66, 3, -6); g.beginPath(); g.ellipse(0, -3, 26, 5, 0, 0, TAU); g.stroke();
        return { top: { x: 0, y: top }, grip: { x: 0, y: -36 } };
      }
      const h = 86, tw = 30, bw = 24;
      if (lvl > 0) { g.fillStyle = drink; g.beginPath(); const yl = -h * lvl, wl = bw + (tw - bw) * lvl; g.moveTo(-bw, 0); g.lineTo(-wl, yl); g.lineTo(wl, yl); g.lineTo(bw, 0); g.closePath(); g.fill(); g.stroke(); }
      g.beginPath(); g.moveTo(-tw, -h); g.lineTo(-bw, 0); g.lineTo(bw, 0); g.lineTo(tw, -h); g.stroke(); seg(g, -tw, -h, tw, -h);
      seg(g, -bw + 2, -8, bw - 2, -8);
      g.strokeStyle = C.white; g.lineWidth = lw * 1.3; seg(g, -tw + 10, -h + 14, -bw + 8, -h * 0.45); g.lineWidth = lw;
      return { top: { x: 0, y: -h }, grip: { x: 0, y: -h * 0.45 } };
    }),
    fork: (g, x, y, s, o) => prop(g, x, y, s, o, (g, o, lw) => {
      // origin = the grip (where a fist closes on the handle); tines point up (rotate with rot)
      const c = col(o.colour, 'white');
      g.fillStyle = c; g.beginPath(); g.moveTo(-6, 76); g.quadraticCurveTo(0, 84, 6, 76); g.lineTo(5, -36); g.lineTo(-5, -36); g.closePath(); g.fill(); g.stroke();
      g.beginPath(); g.moveTo(-5, -34); g.quadraticCurveTo(-14, -44, -14, -58); g.lineTo(14, -58); g.quadraticCurveTo(14, -44, 5, -34); g.closePath(); g.fill(); g.stroke();
      for (const tx of [-12, -4, 4, 12]) { g.fillStyle = c; rr(g, tx - 2.5, -96, 5, 40, 2.5); g.fill(); g.stroke(); }
      let pot = null;
      if (o.potato) { roastPotato(g, 0, -64, 20, o.seed || 7); pot = { x: 0, y: -82 }; for (const tx of [-12, 12]) { g.fillStyle = c; rr(g, tx - 2.5, -100, 5, 14, 2.5); g.fill(); g.stroke(); } }
      return { grip: { x: 0, y: 0 }, tip: { x: 0, y: -96 }, end: { x: 0, y: 80 }, potato: pot };
    }),
    jug: (g, x, y, s, o) => prop(g, x, y, s, o, (g, o, lw) => {
      const c = col(o.colour, 'butter');
      g.beginPath(); g.moveTo(-44, -92); g.bezierCurveTo(-92, -96, -92, -30, -44, -36); g.stroke();
      g.beginPath(); g.moveTo(-46, -84); g.bezierCurveTo(-76, -84, -76, -44, -46, -46); g.stroke();
      g.fillStyle = c; g.beginPath(); g.moveTo(-36, -112); g.lineTo(30, -112); g.quadraticCurveTo(52, -124, 66, -124); g.quadraticCurveTo(48, -108, 46, -92);
      g.bezierCurveTo(64, -60, 52, -6, 34, 0); g.lineTo(-34, 0); g.bezierCurveTo(-54, -6, -62, -64, -40, -92); g.closePath(); g.fill(); g.stroke();
      g.strokeStyle = col(o.band, 'tangerine'); g.lineWidth = lw * 3; g.beginPath(); g.moveTo(-50, -64); g.quadraticCurveTo(4, -56, 56, -64); g.stroke(); g.lineWidth = lw;
      g.strokeStyle = col(o.ink, 'black'); g.beginPath(); g.ellipse(-2, -112, 34, 5, 0, Math.PI, TAU); g.stroke();
      if (o.pour) { g.strokeStyle = col(o.drink, 'white'); g.lineWidth = lw * 3; g.beginPath(); g.moveTo(66, -122); g.quadraticCurveTo(84, -110, 82, -40); g.stroke(); g.lineWidth = lw; }
      return { spout: { x: 66, y: -124 }, handle: { x: -72, y: -64 }, top: { x: 0, y: -112 } };
    }),
    dessert: (g, x, y, s, o) => prop(g, x, y, s, o, (g, o, lw) => {
      plateShape(g, 0, 0, 52, col(o.plate, 'white'), null);
      const sp = col(o.colour, 'butter'), fill2 = col(o.filling, 'pink'), ice = col(o.icing, 'white');
      const L0 = -40, R0 = 34, B = -14, T = -70;
      // slice seen side-on: the tall cut face on the left, the wedge narrowing back to the right
      g.fillStyle = sp; g.beginPath(); g.moveTo(L0, B); g.lineTo(L0, T); g.lineTo(R0, T + 16); g.lineTo(R0, B + 2); g.closePath(); g.fill();
      g.fillStyle = fill2; g.beginPath(); g.moveTo(L0, -38); g.lineTo(R0, -34); g.lineTo(R0, -26); g.lineTo(L0, -28); g.closePath(); g.fill();
      g.fillStyle = ice; g.beginPath(); g.moveTo(L0 - 3, T - 4); g.lineTo(R0 + 3, T + 12); g.lineTo(R0 + 3, T + 22);
      for (let i = 0; i < 4; i++) { const xa = R0 + 3 - (i + 0.5) * 19.5, xb = R0 + 3 - (i + 1) * 19.5; g.quadraticCurveTo(xa, T + 32 - i * 4, xb, T + 18 - i * 4); }
      g.lineTo(L0 - 3, T - 4); g.closePath(); g.fill(); g.stroke();
      g.beginPath(); g.moveTo(L0, T + 6); g.lineTo(L0, B); g.lineTo(R0, B + 2); g.lineTo(R0, T + 22); g.stroke();
      dot(g, -6, T - 10, 11, col(o.cherry, 'tomato')); g.beginPath(); g.arc(-6, T - 10, 11, 0, TAU); g.stroke();
      g.beginPath(); g.moveTo(-4, T - 20); g.quadraticCurveTo(2, T - 34, 12, T - 36); g.stroke();
      if (o.spoon) { g.fillStyle = C.white; g.save(); g.translate(46, -24); g.rotate(-0.6); rr(g, -4, -34, 8, 40, 4); g.fill(); g.stroke(); g.restore(); }
      return { top: { x: -6, y: T - 22 }, plate: { x: 0, y: -10, w: 104 }, push: { x: -56, y: -10 } };
    }),

    // ---- the table FROM ABOVE (origin = centre; 'up' = away from the diner; turn with rot = seat.rot)
    plateTop: (g, x, y, s, o) => prop(g, x, y, s, o, (g, o, lw) => {
      g.fillStyle = col(o.colour, 'white'); g.beginPath(); g.arc(0, 0, 80, 0, TAU); g.fill(); g.stroke();
      g.save(); g.lineWidth = lw * 0.7; if (o.rim) g.strokeStyle = col(o.rim); g.beginPath(); g.arc(0, 0, 60, 0, TAU); g.stroke(); g.restore();
      const items = foodList(o), slots = [[-22, 10], [16, 20], [12, -20], [-20, -22], [32, 0]], out = [], potatoes = [];
      const order = items.map((k2, i) => [k2, i]).filter(q => q[0]).sort((a, b) => (a[0] === 'potato') - (b[0] === 'potato'));
      for (const [k2, i] of order) {
        const [fx2, fy] = slots[i % slots.length];
        if (k2 === 'potato') { roastPotato(g, fx2, fy + 15, 18, 41 + i * 7); potatoes.push({ x: fx2, y: fy }); }
        else if (k2 === 'greens') { blob(g, [[fx2 - 9, fy + 2, 10], [fx2 + 8, fy - 2, 11], [fx2, fy - 10, 10], [fx2 + 2, fy + 9, 9]], g.strokeStyle, lw, C.olive); }
        else if (k2 === 'peas') for (let j = 0; j < 6; j++) { const a = j * 1.05, pr = j ? 9 : 0; dot(g, fx2 + Math.cos(a) * pr, fy + Math.sin(a) * pr, 5, C.olive); g.beginPath(); g.arc(fx2 + Math.cos(a) * pr, fy + Math.sin(a) * pr, 5, 0, TAU); g.stroke(); }
        else if (k2 === 'carrot') for (let j = 0; j < 2; j++) { g.save(); g.translate(fx2 + j * 8, fy - j * 8); g.rotate(0.6 + j * 0.5); g.fillStyle = C.tangerine; rr(g, -16, -5, 32, 10, 5); g.fill(); g.stroke(); g.restore(); }
        out.push({ x: fx2, y: fy, kind: k2, slot: i });
      }
      return { centre: { x: 0, y: 0 }, r: { x: 0, y: 0, r: 80 }, food: out, potatoes };
    }),
    glassTop: (g, x, y, s, o) => prop(g, x, y, s, o, (g, o, lw) => {
      const lvl = o.fill == null ? 0.6 : o.fill;
      if (lvl > 0) dot(g, 0, 0, 14 + 8 * lvl, col(o.drink, 'white'));
      g.beginPath(); g.arc(0, 0, 26, 0, TAU); g.stroke();
      g.save(); g.lineWidth = lw * 0.6; g.beginPath(); g.arc(0, 0, 20, 0, TAU); g.stroke(); g.restore();
      g.save(); g.strokeStyle = C.white; g.lineWidth = lw * 1.4; g.beginPath(); g.arc(0, 0, 21, Math.PI * 1.1, Math.PI * 1.45); g.stroke(); g.restore();
      return { centre: { x: 0, y: 0 } };
    }),
    forkTop: (g, x, y, s, o) => prop(g, x, y, s, o, (g, o) => {
      const c = col(o.colour, 'white');
      g.fillStyle = c; g.beginPath(); g.moveTo(-6, 72); g.quadraticCurveTo(0, 80, 6, 72); g.lineTo(5, -14); g.quadraticCurveTo(14, -24, 14, -40); g.lineTo(-14, -40); g.quadraticCurveTo(-14, -24, -5, -14); g.closePath(); g.fill(); g.stroke();
      for (const tx2 of [-11, -3.7, 3.7, 11]) { g.fillStyle = c; rr(g, tx2 - 2.4, -76, 4.8, 40, 2.4); g.fill(); g.stroke(); }
      return { grip: { x: 0, y: 40 }, tip: { x: 0, y: -76 } };
    }),
    knifeTop: (g, x, y, s, o) => prop(g, x, y, s, o, (g, o) => {
      g.fillStyle = col(o.colour, 'white'); g.beginPath(); g.moveTo(-7, 0); g.lineTo(-7, -66); g.quadraticCurveTo(-6, -82, 8, -84); g.lineTo(8, 0); g.closePath(); g.fill(); g.stroke();
      g.fillStyle = col(o.handle, 'white'); rr(g, -8, -2, 17, 80, 8); g.fill(); g.stroke();
      return { grip: { x: 0, y: 44 }, tip: { x: 0, y: -84 } };
    }),
    napkinTop: (g, x, y, s, o) => prop(g, x, y, s, o, (g, o, lw) => {
      g.fillStyle = col(o.colour, 'tomato'); g.beginPath(); g.moveTo(-32, -58); g.lineTo(32, -58); g.lineTo(32, 58); g.lineTo(-32, 58); g.closePath(); g.fill(); g.stroke();
      g.save(); g.lineWidth = lw * 0.8; seg(g, -32, -14, 32, -46); g.restore();
      g.save(); g.strokeStyle = col(o.stripe, 'white'); g.lineWidth = lw * 1.2; seg(g, -24, 46, 24, 46); g.restore();
      return { centre: { x: 0, y: 0 } };
    }),
    breadBasketTop: (g, x, y, s, o) => prop(g, x, y, s, o, (g, o, lw) => {
      g.fillStyle = col(o.colour, 'tangerine'); g.beginPath(); g.ellipse(0, 0, 86, 62, 0, 0, TAU); g.fill(); g.stroke();
      g.save(); g.lineWidth = lw * 0.7; g.beginPath(); g.ellipse(0, 0, 74, 50, 0, 0, TAU); g.stroke();
      for (let i = 0; i < 18; i++) { const a = i / 18 * TAU; seg(g, Math.cos(a) * 75, Math.sin(a) * 51, Math.cos(a) * 85, Math.sin(a) * 61); } g.restore();
      g.fillStyle = col(o.cloth, 'cream'); g.beginPath(); g.moveTo(-60, -34); g.lineTo(10, -48); g.lineTo(-20, 30); g.closePath(); g.fill(); g.stroke();
      const rolls = [[-26, 6, 0.3], [18, -10, -0.4], [28, 22, 0.9], [-4, 30, 1.6]].slice(0, o.n == null ? 4 : o.n);
      for (const [rx, ry, a] of rolls) {
        g.save(); g.translate(rx, ry); g.rotate(a);
        g.fillStyle = C.tangerine; g.beginPath(); g.ellipse(0, 0, 24, 17, 0, 0, TAU); g.fill();
        g.save(); g.beginPath(); g.ellipse(0, 0, 24, 17, 0, 0, TAU); g.clip(); g.fillStyle = C.butter; g.beginPath(); g.ellipse(4, 5, 22, 15, 0, 0, TAU); g.fill(); g.restore();
        g.beginPath(); g.ellipse(0, 0, 24, 17, 0, 0, TAU); g.stroke(); seg(g, -10, -4, 10, 4);
        g.restore();
      }
      return { centre: { x: 0, y: 0 }, rolls: rolls.map(q => ({ x: q[0], y: q[1] })) };
    }),
    dishTop: (g, x, y, s, o) => prop(g, x, y, s, o, (g, o, lw) => {
      const dc = col(o.colour, 'tomato');
      g.fillStyle = dc; for (const sx of [-1, 1]) { rr(g, sx > 0 ? 124 : -150, -18, 26, 36, 10); g.fill(); g.stroke(); }
      g.beginPath(); g.ellipse(0, 0, 134, 88, 0, 0, TAU); g.fill(); g.stroke();
      g.save(); g.lineWidth = lw * 0.7; g.beginPath(); g.ellipse(0, 0, 116, 72, 0, 0, TAU); g.stroke(); g.restore();
      const pts = [[-84, -30], [-88, 26], [84, -34], [80, 34], [-40, 52], [40, -56]], potatoes = [];
      if (o.kind === 'potatoes') { [[-50, -20], [0, -30], [50, -16], [-30, 24], [22, 22], [70, 26], [-76, 14]].forEach(([px2, py], i) => { roastPotato(g, px2, py + 16, 20, 71 + i * 3); potatoes.push({ x: px2, y: py }); }); }
      else {
        pts.forEach(([px2, py], i) => { if (i < 4) { roastPotato(g, px2, py + 14, 17, 61 + i * 5); potatoes.push({ x: px2, y: py }); } else blob(g, [[px2 - 8, py, 9], [px2 + 7, py - 3, 10], [px2, py + 8, 8]], g.strokeStyle, lw, C.olive); });
        // a roast bird from above: body, wings, two drumsticks with paper frills
        for (const sy of [-1, 1]) { g.save(); g.translate(46, sy * 18); g.rotate(sy * 0.32); g.fillStyle = C.peach; g.beginPath(); g.ellipse(14, 0, 26, 14, 0, 0, TAU); g.fill(); g.stroke(); g.fillStyle = C.white; rr(g, 36, -6, 16, 12, 4); g.fill(); g.stroke(); g.restore(); }
        g.fillStyle = C.peach; g.beginPath(); g.ellipse(-8, 0, 62, 46, 0, 0, TAU); g.fill();
        g.save(); g.beginPath(); g.ellipse(-8, 0, 62, 46, 0, 0, TAU); g.clip(); g.fillStyle = C.tangerine; g.beginPath(); g.ellipse(-26, -24, 60, 40, 0, 0, TAU); g.fill(); g.restore();
        g.beginPath(); g.ellipse(-8, 0, 62, 46, 0, 0, TAU); g.stroke();
        g.beginPath(); g.moveTo(-50, -30); g.quadraticCurveTo(-20, -16, 6, -36); g.moveTo(-50, 30); g.quadraticCurveTo(-20, 16, 6, 36); g.stroke();
        g.save(); g.strokeStyle = C.white; g.lineWidth = lw * 1.3; g.beginPath(); g.arc(-22, -6, 22, Math.PI * 1.05, Math.PI * 1.4); g.stroke(); g.restore();
      }
      if (o.t != null && o.steam !== false) { // steam curls from above, drifting at 12 fps
        const f = F12(o.t); g.save(); g.strokeStyle = C.white; g.lineWidth = lw * 1.2;
        for (let i = 0; i < 3; i++) { const ph = (f + i * 2) % 6, a = i * 2.1 + ph * 0.18, rr2 = 20 + ph * 8; g.beginPath(); g.arc(-8 + Math.cos(a) * rr2, Math.sin(a) * rr2 * 0.7, 10 + ph, a, a + 2.2); g.stroke(); }
        g.restore();
      }
      return { centre: { x: 0, y: 0 }, potatoes, handles: [{ x: -140, y: 0 }, { x: 140, y: 0 }] };
    }),
    phoneTop: (g, x, y, s, o) => prop(g, x, y, s, o, (g, o, lw) => {
      const gl = GLOW[paletteName] || GLOW.bright, glow = col(o.glowColour, gl.glow), glow2 = col(o.glowColour2, gl.glow2), body = col(o.colour, 'black');
      const up = o.face !== 'down', f = F12(o.t || 0);
      if (up && o.glow !== false) { // soft glow ring, breathing in 12 fps steps
        const k2 = [1, 1.04, 1.08, 1.06, 1.02, 0.98][f % 6], R0 = 150 * k2;
        const gr = g.createRadialGradient(0, 0, 30, 0, 0, R0);
        gr.addColorStop(0, hexA(glow, 0.62)); gr.addColorStop(0.45, hexA(glow, 0.3)); gr.addColorStop(1, hexA(glow, 0));
        g.fillStyle = gr; g.beginPath(); g.arc(0, 0, R0, 0, TAU); g.fill();
      }
      g.fillStyle = body; rr(g, -32, -64, 64, 128, 12); g.fill(); g.stroke();
      if (up) {
        g.save(); rr(g, -27, -58, 54, 116, 8); g.clip();
        g.fillStyle = glow; g.fillRect(-27, -58, 54, 116);
        if (o.screen) { g.translate(-27, -58); o.screen(g, 54, 116, o.t || 0); }
        else { g.fillStyle = glow2; const off = (f * 7) % 24; for (let i = -1; i < 6; i++) rr(g, -19, -50 + i * 24 + off, i % 2 ? 38 : 28, 9, 4.5), g.fill(); }
        g.restore();
        g.fillStyle = body; rr(g, -8, -58, 16, 5, 2.5); g.fill();
      } else {
        g.fillStyle = body; rr(g, -24, -56, 26, 26, 8); g.fill(); g.save(); g.strokeStyle = C.white; g.lineWidth = lw * 0.8; rr(g, -24, -56, 26, 26, 8); g.stroke();
        g.beginPath(); g.arc(-15, -47, 4, 0, TAU); g.stroke(); g.beginPath(); g.arc(-7, -39, 4, 0, TAU); g.stroke(); seg(g, 20, -40, 20, 30); g.restore();
      }
      return { centre: { x: 0, y: 0 }, top: { x: 0, y: -64 }, grip: { x: 0, y: 30 } };
    }),
  };
  // ---- food helpers (prop space, black ink already set)
  function plateShape(g, x, y, r, fillC, rimC) {
    g.fillStyle = fillC; g.beginPath(); g.moveTo(x - r * 0.45, y - 9); g.lineTo(x - r * 0.38, y); g.lineTo(x + r * 0.38, y); g.lineTo(x + r * 0.45, y - 9); g.closePath(); g.fill(); g.stroke();
    g.beginPath(); g.ellipse(x, y - 12, r, r * 0.19, 0, 0, TAU); g.fill(); g.stroke();
    if (rimC) { g.save(); g.strokeStyle = rimC; g.lineWidth *= 1.6; g.beginPath(); g.ellipse(x, y - 12, r * 0.86, r * 0.15, 0, 0, TAU); g.stroke(); g.restore(); }
    g.beginPath(); g.ellipse(x, y - 13, r * 0.62, r * 0.09, 0, Math.PI * 0.05, Math.PI * 0.95, true); g.stroke();
  }
  function foodList(o) {
    if (Array.isArray(o.food)) return o.food;
    if (o.food === false) return [];
    const n = o.potatoes == null ? 2 : o.potatoes, list = [];
    for (let i = 0; i < n; i++) list.push('potato');
    while (list.length < 2) list.push(null);
    if (o.greens !== false) list.push(o.greens === 'peas' ? 'peas' : 'greens');
    if (o.carrots) list.push('carrot');
    return list;
  }
  // a roast potato: a lumpy round with a golden crisp crown; (x, y) = bottom centre, r = size
  function roastPotato(g, x, y, r, seed) {
    // a chunky cut roast potato: straight-ish sides, rounded corners, a crisp edge on the upper side
    const R = rng(seed), n = 6, pts = [], a0 = R() * TAU;
    for (let i = 0; i < n; i++) { const a = a0 + i / n * TAU + (R() - 0.5) * 0.5, k = 0.82 + R() * 0.3; pts.push([Math.cos(a) * r * 1.2 * k, Math.sin(a) * r * 0.86 * k]); }
    const by = Math.max(...pts.map(p => p[1]));
    for (const p of pts) { p[0] += x; p[1] += y - by - r * 0.06; }
    const path = (dx, dy) => {
      g.beginPath();
      for (let i = 0; i < n; i++) {
        const p = pts[i], q = pts[(i + 1) % n], pr = pts[(i + n - 1) % n];
        const A = [pr[0] + (p[0] - pr[0]) * 0.7 + dx, pr[1] + (p[1] - pr[1]) * 0.7 + dy], B = [p[0] + (q[0] - p[0]) * 0.3 + dx, p[1] + (q[1] - p[1]) * 0.3 + dy];
        if (i) g.lineTo(A[0], A[1]); else g.moveTo(A[0], A[1]);
        g.quadraticCurveTo(p[0] + dx, p[1] + dy, B[0], B[1]);
      }
      g.closePath();
    };
    g.fillStyle = C.tangerine; path(0, 0); g.fill();
    g.save(); path(0, 0); g.clip(); g.fillStyle = C.butter; path(r * 0.16, r * 0.34); g.fill(); g.restore();
    path(0, 0); g.stroke();
    g.save(); g.strokeStyle = C.white; g.lineWidth *= 1.1; const c0 = pts.reduce((m, p) => [m[0] + p[0] / n, m[1] + p[1] / n], [0, 0]);
    seg(g, c0[0] + r * 0.1, c0[1] + r * 0.05, c0[0] + r * 0.42, c0[1] - r * 0.12); g.restore();
  }
  function broccoli(g, x, y, r, lw, seed) {
    g.fillStyle = C.mint; rr(g, x - r * 0.18, y - r * 1.1, r * 0.36, r * 1.1, r * 0.12); g.fill(); g.stroke();
    const cs = [[x - r * 0.45, y - r * 1.2, r * 0.48], [x + r * 0.42, y - r * 1.25, r * 0.5], [x, y - r * 1.55, r * 0.55]];
    blob(g, cs, g.strokeStyle, lw, C.olive);
  }
  function steam(g, o, xs, y0) {
    if (o.steam === false || o.t == null && !o.steam) return;
    const f = F12(o.t || 0); g.save(); g.strokeStyle = col(o.steamColour, 'white'); g.lineWidth *= 1.2;
    xs.forEach((x0, i) => { const ph = (f + i * 2) % 4, yy = y0 - ph * 6; g.beginPath(); g.moveTo(x0, yy); g.bezierCurveTo(x0 - 10, yy - 12, x0 + 10, yy - 20, x0, yy - 34); g.stroke(); });
    g.restore();
  }
  // Where to put a POPP figure's FEET so its pelvis lands on a seat (a dining seat anchor, or any
  // {x, y, facing, floor}). spec = a POPP cast spec ({leg, ankle}) or a leg length; scale = the figure's scale.
  function sitAt(seat, spec, scale) {
    const k = scale || 1, legU = typeof spec === 'number' ? spec : (spec && spec.leg) || 340;
    const ankU = spec && typeof spec === 'object' && spec.ankle != null ? spec.ankle : legU * 0.08;
    const leg = legU * k, facing = seat.facing || 1, yy = seat.y + 0.38 * leg + ankU * k;
    return { x: seat.x + 0.06 * leg * facing, y: yy, facing, dangle: (seat.floor != null ? seat.floor : yy) - yy };
  }
  function heartPath(g, x, y, r) {
    g.beginPath(); g.moveTo(x, y + r * 0.9);
    g.bezierCurveTo(x - r * 1.4, y - r * 0.1, x - r * 0.7, y - r * 1.2, x, y - r * 0.45);
    g.bezierCurveTo(x + r * 0.7, y - r * 1.2, x + r * 1.4, y - r * 0.1, x, y + r * 0.9); g.closePath();
  }

  function bubble(g, x, y, w, h, o) {
    o = o || {};
    const f = o.t == null ? 9 : F12(o.t), sc = [0, 0.45, 1.14, 0.96, 1.02][Math.min(f, 4)] || 1;
    if (o.t != null && f < 1) return {};
    const lw = o.lw || 2.5, ink = col(o.ink, 'black'), fill = col(o.colour, 'white');
    g.save(); g.translate(x, y); g.scale(sc, sc);
    const tail = o.tail ? [(o.tail[0] - x) / sc, (o.tail[1] - y) / sc] : [-w * 0.3, h * 0.9];
    const bx = Math.max(-w / 2 + 30, Math.min(w / 2 - 30, tail[0] * 0.4)), by = tail[1] > 0 ? h / 2 - 4 : -h / 2 + 4;
    const shape = () => { g.beginPath(); g.roundRect(-w / 2, -h / 2, w, h, Math.min(h / 2, 46)); g.moveTo(bx - 20, by); g.lineTo(tail[0], tail[1]); g.lineTo(bx + 18, by); g.closePath(); };
    g.lineJoin = 'round'; g.strokeStyle = ink; g.lineWidth = lw * 2; shape(); g.stroke(); g.fillStyle = fill; shape(); g.fill();
    if (o.text) {
      const fam = o.font === 'hand' ? FONT.hand : FONT.sans, size = o.size || Math.min(h * 0.42, 44);
      g.fillStyle = col(o.textColour, 'black'); g.font = `${o.font === 'hand' ? 400 : 700} ${size}px "${fam}"`; g.textAlign = 'center'; g.textBaseline = 'middle';
      g.fillText(o.text, 0, o.font === 'hand' ? size * 0.04 : size * 0.02);
    }
    g.restore();
    return { tail: { x: o.tail ? o.tail[0] : x + tail[0], y: o.tail ? o.tail[1] : y + tail[1] } };
  }

  // ------------------------------------------------------------------ LETTERING
  function fam(f) { return FONT[f] || f || FONT.script; }
  function letterLayout(g, text, size, font) {
    g.save(); g.font = `${size}px "${fam(font)}"`;
    const xs = [], ws = [], total = g.measureText(text).width;
    for (let i = 0; i < text.length; i++) { xs.push(g.measureText(text.slice(0, i)).width); ws.push(g.measureText(text[i]).width); }
    g.restore();
    return { xs, ws, total };
  }
  // per-letter drop-in: stretch → squash → overshoot → settle, at 12 fps
  const DROP = [[-0.75, 0.78, 1.32], [-0.3, 0.84, 1.22], [0, 1.3, 0.7], [-0.14, 0.92, 1.1], [0, 1.07, 0.95], [0, 1, 1]];

  function title(g, text, x, y, size, o) {
    o = o || {};
    const cols = (o.colours || ['white', 'violet', 'black']).map(c => col(c));   // reads on sky, tomato, pink, tangerine, olive, bottle
    const face = cols[0], s1 = cols[1] || cols[0], s2 = cols[2] || s1, s3 = cols[3] || s1;
    const depth = o.shadowDepth == null ? Math.round(size * 0.23) : o.shadowDepth;
    const dir = o.dir || [0.42, 1]; const dl = Math.hypot(dir[0], dir[1]); const dx = dir[0] / dl, dy = dir[1] / dl;
    const stripes = o.stripes == null ? 1 : o.stripes, nearFrac = o.near == null ? 0.34 : o.near;
    // bands from the letter outwards: near colour, then far / stripe alternating, always ending on far
    const bands = [s2]; for (let i = 0; i < stripes; i++) bands.push(s3, s2);
    const font = o.font || 'script';
    const L = letterLayout(g, text, size, font);
    const align = o.align || 'center', x0 = align === 'center' ? -L.total / 2 : align === 'right' ? -L.total : 0;
    const animate = o.t != null, tq = animate ? S12(o.t) : 0, stagger = o.stagger == null ? 1 / 12 : o.stagger;
    const fr = animate ? F12(o.t) : 999, boil = o.boil !== false && animate;
    const letters = [];
    for (let i = 0; i < text.length; i++) {
      const ch = text[i]; if (ch === ' ') continue;
      const lf = animate ? fr - Math.round(i * stagger * 12 + (o.delay || 0) * 12) : 99;
      if (lf < 0) continue;
      const k = DROP[Math.min(lf, DROP.length - 1)];
      let bx = 0, by = 0, rot = 0;
      if (boil && lf >= DROP.length) { const h = rng(hash(i, Math.floor(fr / 2))); bx = (h() - 0.5) * size * 0.012; by = (h() - 0.5) * size * 0.012; rot = (h() - 0.5) * 0.012; }
      const w = L.ws[i];
      letters.push({ ch, x: x0 + L.xs[i], w, oy: k[0] * size + by, ox: bx, sx: k[1], sy: k[2], rot });
    }
    g.save(); g.translate(x, y); g.rotate(o.tilt == null ? -0.07 : o.tilt);
    g.font = `${size}px "${fam(font)}"`; g.textBaseline = 'alphabetic'; g.textAlign = 'left';
    const drawL = (Lt, ox, oy, fill, stroke) => {
      g.save(); g.translate(Lt.x + Lt.w / 2 + Lt.ox + ox, Lt.oy + oy); g.rotate(Lt.rot); g.scale(Lt.sx, Lt.sy);
      if (stroke) g.strokeText(Lt.ch, -Lt.w / 2, 0); else { g.fillStyle = fill; g.fillText(Lt.ch, -Lt.w / 2, 0); }
      g.restore();
    };
    // shadow stack, deepest first
    const nearD = Math.max(1, Math.round(depth * nearFrac));
    for (let d = depth; d >= 1; d--) {
      let c;
      if (d <= nearD) c = s1;
      else { const u = (d - nearD - 0.5) / Math.max(1, depth - nearD); c = bands[Math.min(bands.length - 1, Math.floor(u * bands.length))]; }
      for (const Lt of letters) drawL(Lt, dx * d, dy * d, c);
    }
    // face, then a thin inline edge
    const outline = o.outline === undefined ? s2 : (o.outline ? col(o.outline) : null);
    if (outline) { g.strokeStyle = outline; g.lineWidth = Math.max(1.5, size * 0.022); g.lineJoin = 'round'; for (const Lt of letters) drawL(Lt, 0, 0, null, true); }
    for (const Lt of letters) drawL(Lt, 0, 0, face);
    g.restore();
    return { width: L.total, x0: x + x0, x1: x + x0 + L.total, depth };
  }

  function label(g, text, x, y, size, o) {
    o = o || {};
    g.save();
    g.font = `${o.weight || 600} ${size}px "${FONT.sans}", sans-serif`;
    g.fillStyle = col(o.colour, 'black'); g.textAlign = o.align || 'left'; g.textBaseline = o.baseline || 'alphabetic';
    if ('letterSpacing' in g) g.letterSpacing = (o.spacing == null ? 0 : o.spacing) + 'px';
    const s = o.upper ? text.toUpperCase() : text;
    g.fillText(s, x, y);
    const w = g.measureText(s).width; g.restore();
    return { width: w };
  }

  function handwrite(g, text, x, y, size, o) {
    o = o || {};
    const font = o.font || 'hand', L = letterLayout(g, text, size, font);
    const align = o.align || 'left', x0 = align === 'center' ? -L.total / 2 : align === 'right' ? -L.total : 0;
    const fr = o.t == null ? 1e9 : F12(o.t), cps = o.cps || 18, shown = o.t == null ? text.length : Math.floor(S12(o.t) * cps);
    g.save(); g.translate(x, y); if (o.rot) g.rotate(o.rot);
    g.font = `${size}px "${fam(font)}"`; g.textBaseline = 'alphabetic'; g.fillStyle = col(o.colour, 'black');
    for (let i = 0; i < Math.min(shown, text.length); i++) {
      const h = rng(hash(i + 17, o.t == null ? 0 : Math.floor(fr / 2)));
      const jy = (h() - 0.5) * size * 0.05, jr = (h() - 0.5) * 0.06;
      const fresh = o.t != null && i >= shown - 2 ? (i === shown - 1 ? 1.18 : 1.06) : 1;
      g.save(); g.translate(x0 + L.xs[i], jy); g.rotate(jr); g.scale(fresh, fresh); g.fillText(text[i], 0, 0); g.restore();
    }
    g.restore();
    return { width: L.total };
  }

  // ------------------------------------------------------------------ MOTION BITS (12 fps)
  function star4(g, x, y, r, c) {
    g.fillStyle = c; g.beginPath(); g.moveTo(x, y - r);
    g.quadraticCurveTo(x + r * 0.12, y - r * 0.12, x + r, y); g.quadraticCurveTo(x + r * 0.12, y + r * 0.12, x, y + r);
    g.quadraticCurveTo(x - r * 0.12, y + r * 0.12, x - r, y); g.quadraticCurveTo(x - r * 0.12, y - r * 0.12, x, y - r); g.fill();
  }
  function notePath(g, x, y, s, double, c) {
    g.fillStyle = c; g.strokeStyle = c; g.lineWidth = 4 * s; g.lineCap = 'round';
    g.beginPath(); g.ellipse(x, y, 11 * s, 8 * s, -0.4, 0, TAU); g.fill();
    if (double) { g.beginPath(); g.ellipse(x + 34 * s, y - 8 * s, 11 * s, 8 * s, -0.4, 0, TAU); g.fill(); }
    seg(g, x + 9 * s, y - 3 * s, x + 9 * s, y - 52 * s);
    if (double) { seg(g, x + 43 * s, y - 11 * s, x + 43 * s, y - 60 * s); g.lineWidth = 8 * s; seg(g, x + 9 * s, y - 50 * s, x + 43 * s, y - 58 * s); }
    else { g.beginPath(); g.moveTo(x + 9 * s, y - 52 * s); g.quadraticCurveTo(x + 30 * s, y - 40 * s, x + 24 * s, y - 22 * s); g.stroke(); }
  }
  const fx = {
    speedLines(g, x, y, w, h, t, o) {
      o = o || {}; const f = F12(t), r = rng(hash(o.seed || 3, f)), n = o.n || 9, dir = o.dir || -1;
      g.save(); g.strokeStyle = col(o.colour, 'white'); g.lineCap = 'round';
      for (let i = 0; i < n; i++) {
        const yy = y + (i + 0.2 + r() * 0.6) * h / n, len = w * (0.25 + r() * 0.55), xx = dir < 0 ? x + r() * (w - len) : x + w - len - r() * (w - len);
        g.lineWidth = (o.lw || 3) * (r() < 0.3 ? 2 : 1); seg(g, xx, yy, xx + len, yy);
      }
      g.restore();
    },
    burst(g, x, y, R, t, o) {
      o = o || {}; let f = F12(t); if (o.hold && f > 3) f = 3 + (f % 2);
      const sizes = [0.45, 1.18, 1, 0.92, 0.62], k = sizes[f]; if (k == null) return;
      const cs = (o.colours || ['butter', 'white']).map(c => col(c)), n = o.points || 11, r = rng(hash(o.seed || 9, o.hold ? f % 2 : 0));
      const pts = []; for (let i = 0; i < n * 2; i++) { const a = i / (n * 2) * TAU - Math.PI / 2 + (o.hold ? (f % 2) * 0.08 : 0); const rr2 = i % 2 ? R * 0.52 : R * (0.84 + r() * 0.3); pts.push([Math.cos(a) * rr2, Math.sin(a) * rr2]); }
      g.save(); g.translate(x, y); g.scale(k, k);
      if (f < 4) {
        g.fillStyle = cs[0]; g.beginPath(); pts.forEach((p, i) => i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1])); g.closePath(); g.fill();
        g.fillStyle = cs[1]; g.beginPath(); pts.forEach((p, i) => i ? g.lineTo(p[0] * 0.5, p[1] * 0.5) : g.moveTo(p[0] * 0.5, p[1] * 0.5)); g.closePath(); g.fill();
      }
      if (f >= 1) { g.strokeStyle = col(o.ink, 'black'); g.lineWidth = 3 / k; g.lineCap = 'round'; for (let i = 0; i < 8; i++) { const a = i / 8 * TAU + 0.2, r0 = R * (f >= 4 ? 0.9 : 1.15), r1 = R * (f >= 4 ? 1.25 : 1.45); seg(g, Math.cos(a) * r0, Math.sin(a) * r0, Math.cos(a) * r1, Math.sin(a) * r1); } }
      g.restore();
    },
    sweat(g, x, y, s, t, o) {
      o = o || {}; const side = o.side || 1, per = 9, f = F12(t);
      g.save(); g.translate(x, y); g.scale(s * side, s);
      for (let i = 0; i < 2; i++) {
        let lf = f - i * 4; if (o.loop !== false) lf = mod(lf, per); if (lf < 0 || lf > 6) continue;
        const px = 10 + lf * 9, py = -10 - lf * 6 + lf * lf * 2.4, sc = [0.5, 1.15, 1, 1, 0.9, 0.75, 0.5][lf];
        g.save(); g.translate(px + i * 16, py + i * 10); g.rotate(0.5 + lf * 0.12); g.scale(sc, sc);
        g.fillStyle = col(o.colour, 'sky'); g.beginPath(); g.moveTo(0, -22); g.bezierCurveTo(10, -6, 13, 4, 0, 12); g.bezierCurveTo(-13, 4, -10, -6, 0, -22); g.fill();
        g.strokeStyle = C.white; g.lineWidth = 2.5; g.lineCap = 'round'; g.beginPath(); g.arc(0, 2, 6, Math.PI * 0.9, Math.PI * 1.3); g.stroke();
        g.restore();
      }
      g.restore();
    },
    sparkle(g, x, y, s, t, o) {
      o = o || {}; const f = F12(t), n = o.n || 4, r = rng(o.seed || 5), seq = [0, 0.55, 1.15, 0.85, 1, 0.5, 0.2, 0, 0, 0];
      for (let i = 0; i < n; i++) {
        const px = x + (r() - 0.5) * 120 * s, py = y + (r() - 0.5) * 90 * s, sz = (14 + r() * 16) * s, off = Math.floor(r() * 10);
        const k = seq[mod(f + off, seq.length)]; if (k > 0) star4(g, px, py, sz * k, col(o.colour, 'white'));
      }
    },
    hearts(g, x, y, s, t, o) {
      o = o || {}; const f = F12(t), n = o.n || 3, per = 12;
      for (let i = 0; i < n; i++) {
        let lf = f - i * 4; if (o.loop !== false) lf = mod(lf, per); if (lf < 0 || lf >= per) continue;
        const sc = [0.4, 1.2, 1, 1, 1, 1, 1, 1, 1, 0.9, 0.6, 0.3][lf];
        const px = x + (i - 1) * 34 * s + Math.sin(lf * 0.9 + i) * 10 * s, py = y - lf * 14 * s;
        heartPath(g, px, py, 18 * s * sc); g.fillStyle = col(o.colour, 'tomato'); g.fill();
      }
    },
    notes(g, x, y, s, t, o) {
      o = o || {}; const f = F12(t), n = o.n || 3, per = 14;
      for (let i = 0; i < n; i++) {
        let lf = f - i * 5; if (o.loop !== false) lf = mod(lf, per); if (lf < 0 || lf >= per) continue;
        const k = lf === 0 ? 0.5 : lf > per - 3 ? 0.7 : 1;
        g.save(); g.translate(x + i * 30 * s + Math.sin(lf * 0.8 + i * 2) * 12 * s, y - lf * 12 * s); g.rotate(Math.sin(lf * 0.7 + i) * 0.2); g.scale(k, k);
        notePath(g, 0, 0, s, i % 2 === 1, col(o.colour, 'black')); g.restore();
      }
    },
    dust(g, x, y, s, t, o) {
      o = o || {}; const f = F12(t); if (f > 5) return;
      const c = col(o.colour, 'white'), spread = [20, 46, 70, 88, 100, 106][f], rad = [14, 26, 32, 28, 18, 9][f];
      g.save(); g.translate(x, y); g.scale(s, s);
      for (const side of [-1, 1]) {
        const cx = side * spread, circ = [[cx, -rad * 0.8, rad], [cx - side * rad * 0.9, -rad * 0.5, rad * 0.75], [cx + side * rad * 0.8, -rad * 0.4, rad * 0.6]];
        if (f >= 3) blob(g, circ, c, 2.5, col(o.bg, 'pink'), false); else blob(g, circ, c, 2.5, c, true);
      }
      if (f <= 1) { g.strokeStyle = c; g.lineWidth = 2.5; g.lineCap = 'round'; seg(g, -40, -6, -70 - f * 30, -6); seg(g, 40, -6, 70 + f * 30, -6); }
      g.restore();
    },
  };

  const POPW = Object.assign({
    C, col, rng, F12, S12, FONT, loadFonts, bg, DEFAULTS, setPalette, PALETTES,
    PLACES: Object.keys(places),
    place(name, g, opts) { const k = /^bus ?stop$/i.test(name) ? 'busStop' : name; return places[k](g, opts); },
    sitAt, tableTop, GLOW, title, label, handwrite, bubble, fx, cloudTree: (g, x, base, size, o) => cloudTree(g, x, base, size, Object.assign({ ink: C.white, lw: 2.75, fill: C.pink, seed: 1 }, o, { ink: col((o || {}).ink, 'white'), fill: col((o || {}).fill, 'pink') })),
    PROPS: Object.keys(PROPS).concat(['bubble']),
  }, places, PROPS);
  POPW.SCRIPT_FONT = `200px "${FONT.script}"`;
  Object.defineProperty(POPW, 'palette', { get: () => paletteName, enumerable: true });
  // fonts start loading as soon as the kit loads; POPW.ready resolves true (or false if they could not load)
  POPW.ready = (typeof document !== 'undefined' && typeof FontFace !== 'undefined')
    ? loadFonts().catch(e => { console.warn('POPW: fonts did not load', e); return false; }) : Promise.resolve(false);
  root.POPW = POPW;
})(typeof window !== 'undefined' ? window : globalThis);
