/*!
 * ep02_kit.js: the base every Episode 02 kit file builds on. Owner: the director. Kit files never patch it: ask.
 *
 * LOAD ORDER (every page and sheet):
 *   pop-test/kit/pop_world.js, pop-test/kit/pop_people.js, brain-dose/kit/bd_research.js,
 *   ep02/kit/ep02_kit.js, then nora.js, family.js, sets.js, machine.js, research.js (any order: none may need another at
 *   load time; look other pieces up at CALL time and draw a plain fallback when one is missing).
 *
 * ADDS ONE KEY to each shared kit, POPW.ep02 and POPP.ep02, and poses named e2_* to POPP's pose table. Nothing in POPW,
 * POPP or BDR is replaced, wrapped or patched, and the palette is not switched here (pages call
 * POPW.setPalette('editorial')). Deterministic: no Math.random, no clock.
 *
 *   POPW.ep02.TOK                     the episode's colours (design/LOOK.md gives each its one meaning)
 *   POPW.ep02.LW                      2.75: the ink line at 1080p (a page pushed in by k passes lw = LW / k where the look needs it)
 *   POPW.ep02.add(kind, name, fn)     kind 'set' | 'prop' | 'graphic': POPW.ep02[name] = fn; refuses a name already taken
 *   POPW.ep02.sets / props / graphics the names added, in order
 *   POPW.ep02.banned(hex) -> name | null, POPW.ep02.guard(value, where)   throws on a banned colour anywhere in value
 *   POPW.ep02.has(name)               is a piece loaded (use it for fallbacks)
 *   POPW.ep02.col(c, dflt, where)     every colour OPTION a kit takes goes through this: a token's name ('plum') gives its
 *                                     hex, a token's own hex passes, nothing given (or true) gives dflt (a name or a hex);
 *                                     anything else (a CSS name, another hex, Episode 01's colours) throws
 *   POPW.ep02.tone(c, dflt, where)    the same for a skin or hair option: also passes the shared rig's own skin and hair
 *                                     tones (read from POPP.cast and POPP.ep02.cast at call time)
 *
 * PALETTES: act pages call POPW.setPalette('editorial') and must NOT call POPP.setPalette: the people stay on the shared
 * rig's 'bright' palette, which is what every Episode 02 figure (nora28, nora12, nora10, boy, the class) was coloured
 * and proofed on; switching it repaints their clothes.
 *
 *   POPP.ep02.cast                    the episode's people: id -> spec (not in POPP.cast)
 *   POPP.ep02.addCast(id, spec, draw) registers a person; draw(g, spec, opts) -> info is optional (a custom figure
 *                                     function for that id: mouths, ages, beds); guarded for banned colours
 *   POPP.ep02.figure(g, who, opts)    draws a cast id through its draw function, else POPP.figure(g, spec, opts)
 *   POPP.ep02.addPoses({e2_name: def})  adds poses to POPP._POSES; every name must start with e2_ and be new
 *   POPP.ep02.add(name, fn)           a hook (a close-up, a hand, a crowd): POPP.ep02[name] = fn; refuses a taken name
 *   POPP.ep02.poses / hooks           the names added
 *   POPP.ep02.SCALE                   {adult: .93, nora12: .80, nora10: .72, ellie6: .60, boy: .80}: figure scale of an
 *                                     adult in a set drawn at scale 1, and each child's HEIGHT as a fraction of the adult's
 */
(function (root) {
  'use strict';
  const POPW = root.POPW, POPP = root.POPP;
  if (!POPW || !POPP || !POPP._POSES) throw new Error('ep02_kit.js: load pop_world.js and pop_people.js first');
  if (POPW.ep02 || POPP.ep02) throw new Error('ep02_kit.js: loaded twice');

  const TOK = Object.freeze({
    // series
    forest: '#23432F', forestDeep: '#1B3526', cream: '#F3E6C8', paper: '#FAF6EC', line: '#F6EEDC', ink: '#1B1820',
    soft: '#6B6470', rule: '#D9D1BF', grid: '#D6CBB0',
    // tonight (2 a.m.): Nora's bedroom, Ellie's kitchen
    night: '#26334A', nightLit: '#36486A', nightDeep: '#1B2536',
    // school, sixteen years ago
    moss: '#8A8A45', mossDeep: '#6E6E36', mossPale: '#A9A866',
    // the family home, years ago: the bunk-bed room, the birthday kitchen
    plum: '#7B5E8C', plumDeep: '#5E4670', plumPale: '#A8909F',
    // reserved: the record light, the red button, the red dot. Nothing else is red.
    rec: '#C4553D',
    // reserved: the Relief Machine's brass and its tickets (and the wordmark's underline). Nothing else is ochre.
    ochre: '#D8A84E', ochreDeep: '#B8873A', ticket: '#E8C77A',
    // clothes and small things
    slate: '#5F7FA0', slatePale: '#8FA7C0', burnt: '#D9783F', burntDeep: '#B85F2C',
  });

  // Episode 01's reserved colours are not used here: shoe yellow (within 40 a channel), the lavenders and the glow (within 28)
  const BANNED = [['shoe yellow', '#F8CC00', 40], ['shoe yellow shade', '#E0B000', 40], ['lavender', '#B7A6E3', 28], ['pale lavender', '#E4DCF6', 28],
    ['deep lavender', '#8F7CC2', 28], ['notification glow', '#86CFEA', 28], ['pale glow', '#CDEFFA', 28], ['stand-in magenta', '#FF2BD6', 28]];
  const rgb = h => { const m = /^#?([0-9a-f]{6})$/i.exec(h); if (!m) return null; const n = parseInt(m[1], 16); return [n >> 16, (n >> 8) & 255, n & 255]; };
  function banned(v) {
    if (typeof v !== 'string') return null;
    const c = rgb(v.length === 4 && v[0] === '#' ? '#' + v[1] + v[1] + v[2] + v[2] + v[3] + v[3] : v); if (!c) return null;
    for (const [name, hex, tol] of BANNED) {
      const b = rgb(hex);
      if (/lavender/.test(name) && !(c[2] > c[0] + 6 && c[2] > c[1] + 6)) continue;   // a lavender is purple: blue leads (paper #FAF6EC is not one)
      if (Math.abs(c[0] - b[0]) <= tol && Math.abs(c[1] - b[1]) <= tol && Math.abs(c[2] - b[2]) <= tol) return name;
    }
    return null;
  }
  function guard(v, at, seen) {
    seen = seen || new Set();
    const bad = banned(v);
    if (bad) throw new Error('ep02 kit: ' + at + ' ' + v + ' is ' + bad + ' (not used in Episode 02)');
    if (v && typeof v === 'object' && !seen.has(v)) { seen.add(v); for (const k in v) guard(v[k], at + '.' + k, seen); }
    return v;
  }
  guard(TOK, 'TOK');

  const W = { TOK, LW: 2.75, banned, guard, sets: [], props: [], graphics: [] };
  W.add = function (kind, name, fn) {
    const list = { set: W.sets, prop: W.props, graphic: W.graphics }[kind];
    if (!list) throw new Error('POPW.ep02.add: kind is set | prop | graphic');
    if (name in W) throw new Error('POPW.ep02.add: "' + name + '" is taken');
    if (typeof fn !== 'function') throw new Error('POPW.ep02.add: "' + name + '" needs a function');
    W[name] = fn; list.push(name); return fn;
  };
  W.has = name => typeof W[name] === 'function';
  // colour options: a token's name or value only (and, for skin and hair, the shared rig's own tones)
  const TOKV = new Map(Object.keys(TOK).map(k => [TOK[k].toUpperCase(), TOK[k]]));
  function rigTones() {
    const out = new Set(), walk = (v, key, inHair, seen) => {
      if (typeof v === 'string') { if (/^#[0-9a-f]{6}$/i.test(v) && (key === 'skin' || inHair || key === 'beard' || key === 'brow')) out.add(v.toUpperCase()); }
      else if (v && typeof v === 'object' && !seen.has(v)) { seen.add(v); for (const k in v) walk(v[k], k, inHair || k === 'hair', seen); }
    };
    walk(POPP.cast || {}, '', false, new Set()); if (POPP.ep02) walk(POPP.ep02.cast, '', false, new Set());
    return out;
  }
  function resolve(c, dflt, where, tones) {
    if (!c || c === true) c = dflt;
    let v = typeof c === 'string' ? (typeof TOK[c] === 'string' ? TOK[c] : TOKV.get(c.toUpperCase()) || null) : null;
    if (!v && tones && typeof c === 'string' && /^#[0-9a-f]{6}$/i.test(c) && rigTones().has(c.toUpperCase())) v = c;
    if (!v) throw new Error('ep02 ' + (where || 'kit') + ': colour "' + c + '" is not a token of POPW.ep02.TOK' + (tones ? ' or a shared skin / hair tone' : ''));
    guard(v, where || 'colour'); return v;
  }
  W.col = (c, dflt, where) => resolve(c, dflt, where, false);
  W.tone = (c, dflt, where) => resolve(c, dflt, where, true);
  POPW.ep02 = W;

  const P = { cast: {}, poses: [], hooks: [], banned, guard, _draw: {}, SCALE: Object.freeze({ adult: 0.93, nora12: 0.80, nora10: 0.72, ellie6: 0.60, boy: 0.80 }) };
  P.addCast = function (id, spec, draw) {
    if (id in P.cast) throw new Error('POPP.ep02.addCast: "' + id + '" is taken');
    if (POPP.cast && id in POPP.cast) throw new Error('POPP.ep02.addCast: "' + id + '" is a shared cast id');
    guard(spec, 'cast.' + id); P.cast[id] = spec; if (draw) P._draw[id] = draw; return spec;
  };
  P.figure = function (g, who, opts) {
    if (typeof who === 'string' && P.cast[who]) return P._draw[who] ? P._draw[who](g, P.cast[who], opts || {}) : POPP.figure(g, P.cast[who], opts);
    return POPP.figure(g, who, opts);
  };
  P.addPoses = function (defs) {
    for (const name of Object.keys(defs)) {
      if (!/^e2_/.test(name)) throw new Error('POPP.ep02.addPoses: "' + name + '" must start with e2_');
      if (name in POPP._POSES) throw new Error('POPP.ep02.addPoses: "' + name + '" exists');
    }
    for (const name of Object.keys(defs)) { POPP._POSES[name] = defs[name]; P.poses.push(name); }
  };
  P.add = function (name, fn) {
    if (name in P) throw new Error('POPP.ep02.add: "' + name + '" is taken');
    if (typeof fn !== 'function') throw new Error('POPP.ep02.add: "' + name + '" needs a function');
    P[name] = fn; P.hooks.push(name); return fn;
  };
  P.has = name => typeof P[name] === 'function';
  POPP.ep02 = P;
})(typeof window !== 'undefined' ? window : globalThis);
