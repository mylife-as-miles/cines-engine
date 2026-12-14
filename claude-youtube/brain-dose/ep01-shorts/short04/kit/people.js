/* =====================================================================================
   Short 04 cast: "Why Anger Is Contagious"                               short04/kit/people.js
   =====================================================================================
   Owner: Short 04 cast. A plain script. Load it AFTER pop-test/kit/pop_people.js (and pop_world.js); kit/world.js
   (Sets) may load before or after it:
     <script src="../../../../pop-test/kit/pop_world.js"></script>
     <script src="../../../../pop-test/kit/pop_people.js"></script>
     <script src="../kit/people.js"></script>

   What it does, and what it never does
     - Adds 31 poses named s04_* to POPP's pose table (POPP._POSES); a name that already exists is never replaced.
       Everything else lives under POPP.short04. No existing pose, cast spec, function or export changes, and
       pop_people.js is untouched. Proof: kit/cast_sheet/proof.json, PASS 0 px (every drawing of every pre-existing
       pose on Sam on both palettes, every cast id, the option paths; run cast_sheet/shoot.js proof).
     - The new cast are specs in POPP.short04.cast (not in POPP.cast); draw them with POPP.short04.figure or a hook.
     - Deterministic: poses are picked from opts.t (s; drawings on 2s, the 1s keys marked) or opts.drawing. There is no
       Math.random and no clock.
     - Banned colours are refused at load (throws): within 40 of #F8CC00, within 28 of the lavenders #B7A6E3, #E4DCF6
       and #8F7CC2 (when purple), within 28 of #86CFEA. Anger is muted terracotta #C4553D. No plum on people (Sets
       keeps it for the source card's [n]).
     - Sam never looks to camera; the visitor's mouth never moves; there is no victory pose.
     - Sheets: kit/cast_sheet/short04_cast_1_cast.png, _2_tea, _3_machine, _4_research (sheet.html, shoot.js).

   Frame and units
     1080 x 1920 page px, camera at rest. Lines are 2.75 px; the passers-by are 2.2 (opts.lw; a page pushed in by a g
     transform passes lw 2.75 / k). figure() returns info in DEVICE px like POPP. The hooks return it in the CALL's
     coordinates; info.device keeps device px.

   ---- API (one line each) -------------------------------------------------------------------------------------
   POPP.short04.figure(g, who, o) -> info   who: 'sam' | 'visitor' | 'p1' | 'p1b' | 'p2' | 'p3' | 'city_a'..'city_e' | any POPP id | a spec
     o = POPP.figure's opts (x, y, scale, facing, pose, t | drawing, mod, aimF / aimB, holdF, seat, table, expr, view, lw), plus:
       anchor 'waist'    x, y = the waist of the pose's drawing 0 instead of the feet (standing poses)
       seat, table       POPP's (seat {x, y, floor} = the seat top; table {top}); desk keys put both hands on the top
       anger 0-1         quiet anger: the brow's inner half down and in, a lid glare, a set mouth (no shout); cast default
       flush 0-1         a muted terracotta wash on the cheek (the visitor's default is .35)
       calm 1            level brows and a flat mouth (watching; not a smile)
       gaze [dx, dy]     moves the eye dot (-1..1; +x the way the head looks, +y down)
       blink 1 | 2       half | shut
       mouth             'soft' (the tea) | 'press' (effort) | 'flat'; keys carry it and opts win
       sphere            true = draw it (Sets' POPW.short04.sphere when loaded, else the stand-in disc), or a function
                         (g, {x, y, r, squash [sx, sy], lw, facing, which 1 | 2, outline}); falsy = not drawn (info still has it)
       sphereR           the held sphere's radius, page px (default SR 92 x scale). v2: hold_seat, anger_seat, set_down,
                         observe and watch_belt draw exactly this on every drawing (no radius change inside a pose)
       radii {tag: r}    a named radius ('give', 'stack') for keys that hand over (v2: 'rest' is gone)
       sphereOutline     outline the sphere too: true | colour | false; default = opts.outline
       aims {tag: [x, y]}  page targets: give, rest, lap, handle, cup, stack, heap (the hooks fill them from the marks)
                         v2 tea table: aims.rest = where the set-down lands (its x; the centre sits on table.top - r);
                         aims.over = the top of the set-down's arc (default: u .55 from lap to rest, just clear of the
                         keep-outs); aims.clear {x0, x1, y} | [x0, x1, y] = the keep-out over the cup every sphere stays
                         above (default x 522-678, y 1026 = the rim less 72); aims.steam = the steam's box (566-634, top
                         959), which the set-down (sphere and arms) also clears; false turns either off
       lapR              v2: the radius aims.lap was marked for; another sphereR then moves with the lap hold (on the
                         thighs, against the belly). Not set by default: aims.lap is the centre as given
       to [x, y]         s04_sam_step_off's landing mark (default (-20, 1580)); belt = the drop in px instead
       outline colour    an outline figure (absent look, e.g. C.line); outlineFill = the field colour inside it
       cup               (g, a) draws the cup in hand on the sip, a = {x, y, tilt, s, handle, slosh, facing}; default
                         Sets' POPW.short04.cupInHand when loaded; false = POPP's teacup
       under (g)         drawn after the body and before the arms and sphere (e.g. the table between two people)
       layer             'back' | 'body' (with the face) | 'farArm' | 'sphere' | 'nearArm' | 'arms' | 'front' | 'table';
                         no layer = back, body, under, farArm, sphere, nearArm in that order
     info adds: sphere {x, y, r, squash, held} on every drawing with a sphere (the last place after a release);
       anchors {handF, handB, armF, chest} while holding; sphere2 {x, y, r, squash, z 'front' | 'back'} (the stack);
       eyes, eyeL, eyeR, head, face; release (true on the release drawing); cupHeld; cup (the cup argument); anger; flush
   Hooks (role defaults from the director's marks; info in the call's coordinates; every opt above still works):
   POPP.short04.samTea(g, o)      Sam seated, seat (250, 1345), floor 1560, scale 1.5, table top 1190; lap r 136; pose s04_sam_tea
                                  (aims.clear / aims.steam = Sets' cup; the hand-over CONTACT aims.give (610, 864), r 160)
   POPP.short04.visitorTea(g, o)  the visitor, feet (860, 1560), scale 1.5, facing -1, r 160; pose s04_vis_hold; over the
                                  table the sphere rides up and out, its lower edge on or above aims.clear
   POPP.short04.samBelt(g, o)     Sam on the belt, feet (360, 1300), scale 1.15, r 108 (stack 100); pose s04_sam_conveyor
   POPP.short04.samFloor(g, o)    Sam off the belt, feet (-20, 1580), scale 1.3; pose s04_sam_watch_belt
   POPP.short04.replay(g, o)      the visitor as an outline (cream line), feet (700, 1300), facing -1, r 100; s04_vis_give
   POPP.short04.participant(g, o) research [1]: o.n 0 (A, p1: seat (190, 950), desk 832) | 1 (B, p1b: (190, 1400), 1282)
   POPP.short04.recall(g, o)      research [2]: p2 at (250, 1380), desk 1262; o.side 'left' (p2 dwell) | 'right' (p3 reframe), scale .7
   POPP.short04.passerBy(g, o)    the street: o.n 0-2 near (x 175 / 520 / 860, ground 1420, scale .84, r 48), 3-4 far (330 / 640, 1120, .5, r 30)
   POPP.short04.face(g, x, y, r, mood, {who 0-5, lw}) -> {x, y, r}   a front stimulus face; r = half its height (r < 5 = a scale s: r 80 s); mood -1 angry .. 1 happy
   POPP.short04.userInfo(g, info) -> info   device px -> g's current coordinates (info.device kept)
   POPP.short04.drawingAt(pose, t) -> {drawing, done, frame, frames}   on 2s (1s keys), looping from loopFrom
   POPP.short04.durationOf(pose) -> s   one pass
   POPP.short04.passDrawings(n) -> [drawings]   s04_sam_receive_stack squeezed into an n-drawing pass (4-12)
   POPP.short04.cupHeld(pose, drawing) -> bool   the cup is in his hand (s04_sam_sip 2-5)
   POPP.short04.release(pose) -> drawing | null   the drawing where the sphere is let go (set_down 4, vis_give 3, city_give 3)
   POPP.short04.loopFrom(pose) -> drawing | null   the drawing a pose loops back to (p2_dwell 3, p2_reframe 3)
   POPP.short04.standInSphere(g, {x, y, r, squash, outline, lw})   the cast's stand-in disc
   POPP.short04.cast | city | poses | staging | colors | SR | version   specs, passer-by ids, pose names, marks, colours
   POPP.short04.banned(hex) -> name | null   which banned colour a hex is

   ---- poses (drawings; on 2s unless marked) ----------------------------------------------------------------
   Sam, seated (samTea): s04_sam_tea (2, hands round the cup), s04_sam_sip (8; the cup in hand on 2-5),
     s04_sam_jostle (5; 1-2 on 1s: the bump, the slosh), s04_sam_receive_seat (6; 2 = CONTACT at aims.give, 3 = the
     weight), s04_sam_anger_seat (5; anger 0 -> 1: shoulders up, brows down, jaw set), s04_sam_hold_seat (2; ALONE),
     s04_sam_set_down (7; up over the cup and its steam to aims.rest, 3 = DOWN (on table.top), 4 = RELEASE, 5-6 =
     hands back round the cup; the sphere stays on the table)
   Sam, standing: s04_sam_hold_stand (2), s04_sam_conveyor (2 on 1s: the judder), s04_sam_receive_stack (6 a pass:
     a second sphere ON TOP, it teeters, rolls over his shoulder and down behind; aims.heap sends it to the heap),
     s04_sam_step_off (6; opts.to), s04_sam_observe (3), s04_sam_watch_belt (7; the brief active hold: a blink, a breath)
   The visitor: s04_vis_stand (2), s04_vis_hold (2), s04_vis_walk_in (8, carrying it low), s04_vis_walk (8, fists),
     s04_vis_give (6; 2 = CONTACT, 3 = RELEASE), s04_vis_turn (2), s04_vis_walk_away (4, back view),
     s04_vis_exit (5; aims.handle, the door pulled open). v2 back view: a plain coat back (no cardigan front), both
     arms hang at the sides outside the coat; the exit's reaching arm is tucked behind the coat, the elbow out
   Participants: s04_p1_watch (2), s04_p1_remember (4; lips pressed, fingers tapping), s04_p2_recall (3; the eyes go up),
     s04_p2_dwell (5; chin on the hand, head down, a rock; loops from 3), s04_p2_reframe (8; the hand down, leans back,
     an even look, a blink; loops from 3)
   Passers-by: s04_city_walk (8), s04_city_carry (8), s04_city_hold (2), s04_city_give (5; 2 = CONTACT = take 1, 3 = the
     COPY: the giver keeps one), s04_city_take (5; 2 = the weight)

   ---- v2 (2026-12-14, the author's notes) -------------------------------------------------------------------
     The hand-over goes over the cup (lower edge 72 px or more above the rim); the set-down's arms and sphere pass above
     the cup and its steam at any sphereR 90-140; one radius from the hold to the table; the visitor's back view.
     New options: aims.clear, aims.steam, aims.over, lapR (above). Key fields: sph.clr 1 | 2 (keep-outs), sph.out (the
     lift carries it out, away from the body), sph.up, sph.u, hand el (elbow above the steam), letgo, and tea {...}: how
     a key plays at the tea table (aims.clear set; s04_vis_give 1-3), so the belt's replays draw as in v1.
   ===================================================================================== */
(function (W) {
  'use strict';
  const POPP = W.POPP;
  if (!POPP || !POPP._POSES) throw new Error('short04 people.js: load pop-test/kit/pop_people.js first');
  const POSES = POPP._POSES;

  // ---- small helpers (pop_people.js's own, copied; it does not export them)
  const isObj = x => x && typeof x === 'object' && !Array.isArray(x);
  function merge(a, b) {
    if (!isObj(b)) return b === undefined ? a : b;
    const o = Object.assign({}, isObj(a) ? a : {});
    for (const k in b) o[k] = isObj(b[k]) && isObj(o[k]) ? merge(o[k], b[k]) : b[k];
    return o;
  }
  const X = (base, over) => merge(base, over);
  const lg = (x, y, a, b, x2) => Object.assign({ f: [x, y], a: a || 0, b: b == null ? 1 : b }, x2);
  const am = (x, y, s, b, r, z, x2) => Object.assign({ h: [x, y], s: s || 'relax', b: b == null ? -1 : b, r: r || 0, z: z || 'front' }, x2);
  const add = (a, b) => [a[0] + b[0], a[1] + b[1]], sub = (a, b) => [a[0] - b[0], a[1] - b[1]];
  const mul = (a, s) => [a[0] * s, a[1] * s], lerp = (a, b, t) => a + (b - a) * t;
  const lerp2 = (a, b, t) => [lerp(a[0], b[0], t), lerp(a[1], b[1], t)];
  const clamp = (x, a, b) => Math.max(a, Math.min(b, x));
  const D2R = Math.PI / 180, TAU = Math.PI * 2;
  const copy = v => JSON.parse(JSON.stringify(v));
  const KEY = (pose, d) => { const k = copy(POSES[pose].keys[d]); for (const f of ['fr', 'ones', 'settle', 'smear', 'fol']) delete k[f]; return k; };
  // an arm that REPLACES another when merged (POPP merges opts.mod into the key): the old arm's other fields go null
  const replaceArm = (old, nu) => { const r = Object.assign({}, nu); for (const f in (old || {})) if (!(f in r)) r[f] = null; return r; };
  const P2 = v => v == null ? null : Array.isArray(v) ? v : [v.x, v.y];

  // ---- colours: Short 04's page 2 (forest, ochre, paper; anger = muted terracotta) and the editorial family (bible 07)
  const C = {
    ink: '#16121a', forest: '#23432F', ochre: '#D8A84E', paper: '#FAF6EC', cream: '#F3E6C8', line: '#F6EEDC',
    terracotta: '#C4553D', slate: '#5F7FA0', teal: '#3E6B6A', umber: '#7A5A44', moss: '#8A8A45', mint: '#A9C9B5', burnt: '#D9783F'
  };
  const LW = 2.75, LW_CITY = 2.2;
  const SR = 92;    // the sphere's radius at scale 1 (px): the director's r 136 in Sam's lap at 1.5, r 108 on the belt at 1.15

  // ================================================================== the cast (specs; POPP.cast is not touched)
  const CAST = {};
  // The visitor: an ordinary adult of Sam's age, plain and international. A long slate-charcoal knit coat, a muted terracotta
  // top under it (the one accent: anger's colour, kept low), dark trousers and lace-ups, a short dark bob, warm brown
  // skin. Silent: the mouth never moves. Angry throughout (anger 1, flush .35 by default; opts win).
  CAST.visitor = {
    id: 's04_visitor', name: 'The visitor', role: 'Brain Dose Short 04', ep: 1, seed: 211, expr: 'neutral', anger: 1, flush: .35,
    head: 64, neck: 20, neckW: 24, torso: 184, leg: 318, arm: 284, ankle: 23, hipW: 24, shW: 48, hand: 70, shoe: 108,
    body: { hip: 50, waist: 42, chest: 48, sh: 46, bust: 8 },
    legW: { thigh: 44, knee: 30, calf: 32, ankle: 19 }, armW: { up: 26, el: 22, fo: 24, wr: 18 },
    skin: '#9a6142', face: { nose: 'pointy', ear: 1, brow: 1, lash: 1, eyeY: -.54 },
    hair: { type: 'bob', color: '#1d1613' },
    top: { type: 'cardigan', color: '#4a5059', armShade: '#40454d', inner: '#b0644f', sleeve: 1, ease: 14, hem: -.30, buttons: '#33373e', pocket: 1 },
    bottom: { type: 'wide', color: '#2c2a30', w: [56, 48, 46], cuff: 0, lines: '#1d1c21' },
    socks: { color: '#2c2a30', h: .1 },
    shoes: { type: 'lace', color: '#2b2522', sole: '#1c1816', shade: '#3a312d', lace: '#1c1816' },
    cloth: { hem: 1, tails: 1.2, sleeve: .6, flap: .8 },
    acc: {}, over: {}, lw: LW
  };
  // v2: seen from behind (view 'back') the visitor's coat is drawn as a plain back (POPP's blazer back: a centre seam, the
  // collar), not the cardigan's front (its V, buttons and pocket would read as the coat's front under a back-view head)
  const BACK_TOP = { s04_visitor: { type: 'blazer', color: '#4a5059', armShade: '#40454d', sleeve: 1, ease: 12, sleeveEase: 14, hem: -.30 } };
  // Research [1], participant A: a young man, round glasses, a slate jumper over a cream collar, a short crop.
  CAST.p1 = {
    id: 's04_p1', name: 'Participant A (desk)', role: 'Brain Dose Short 04', ep: 1, seed: 223, expr: 'neutral',
    head: 64, neck: 22, neckW: 24, torso: 182, leg: 318, arm: 282, ankle: 22, hipW: 22, shW: 48, hand: 70, shoe: 108,
    body: { hip: 46, waist: 42, chest: 48, sh: 48 },
    legW: { thigh: 42, knee: 29, calf: 31, ankle: 19 }, armW: { up: 26, el: 22, fo: 24, wr: 18 },
    skin: '#d9a27a', face: { nose: 'button', ear: 1, brow: 1, eyeY: -.54 },
    hair: { type: 'crew', color: '#2a1d16' },
    top: { type: 'jumper', color: C.slate, band: C.cream, ease: 12, long: .06 },
    bottom: { type: 'wide', color: '#3b3a42', w: [56, 48, 46], cuff: 0, lines: '#29282e' },
    socks: { color: '#3b3a42', h: .1 },
    shoes: { type: 'lace', color: '#4a3f3a', sole: '#2e2724', shade: '#3a312d', lace: '#2e2724' },
    acc: { glasses: 'round' }, over: {}, lw: LW
  };
  // Research [1], participant B: a woman in her thirties, hair in two puffs, a moss shirt, forest trousers.
  CAST.p1b = {
    id: 's04_p1b', name: 'Participant B (desk)', role: 'Brain Dose Short 04', ep: 1, seed: 229, expr: 'neutral',
    head: 64, neck: 22, neckW: 23, torso: 180, leg: 314, arm: 280, ankle: 22, hipW: 24, shW: 46, hand: 68, shoe: 104,
    body: { hip: 50, waist: 42, chest: 46, sh: 44, bust: 9 },
    legW: { thigh: 44, knee: 30, calf: 32, ankle: 19 }, armW: { up: 25, el: 21, fo: 23, wr: 18 },
    skin: '#7a4a33', face: { nose: 'long', ear: 0, brow: 1, lash: 1, eyeY: -.54 },
    hair: { type: 'puffs', color: '#1a1310' },
    top: { type: 'shirt', color: C.moss, sleeve: .96, ease: 10 },
    bottom: { type: 'wide', color: C.forest, w: [58, 50, 48], cuff: 0, lines: '#183022' },
    socks: { color: C.forest, h: .1 },
    shoes: { type: 'lace', color: '#3a302b', sole: '#221d1a', shade: '#2e2724', lace: '#221d1a' },
    cloth: { hem: .8, sleeve: .6, flap: .6 }, acc: {}, over: {}, lw: LW
  };
  // Research [2]: a woman in her forties, brown hair in a bun, a teal cardigan over cream, slate trousers. (No plum on
  // people: Sets keeps plum #7B5E8C for the source card's [n].)
  CAST.p2 = {
    id: 's04_p2', name: 'Participant (recall)', role: 'Brain Dose Short 04', ep: 1, seed: 227, expr: 'neutral',
    head: 64, neck: 22, neckW: 23, torso: 180, leg: 314, arm: 280, ankle: 22, hipW: 24, shW: 46, hand: 68, shoe: 104,
    body: { hip: 50, waist: 42, chest: 46, sh: 44, bust: 9 },
    legW: { thigh: 44, knee: 30, calf: 32, ankle: 19 }, armW: { up: 25, el: 21, fo: 23, wr: 18 },
    skin: '#e0a986', face: { nose: 'pointy', ear: 0, brow: 1, lash: 1, eyeY: -.54 },
    hair: { type: 'bun', color: '#5a3424' },
    top: { type: 'cardigan', color: C.teal, armShade: '#355c5b', inner: C.cream, sleeve: .94, ease: 9, hem: -.14, buttons: C.cream, pocket: 0 },
    bottom: { type: 'wide', color: '#3f4a5a', w: [58, 50, 48], cuff: 0, lines: '#2c3440' },
    socks: { color: '#3f4a5a', h: .1 },
    shoes: { type: 'lace', color: '#3a302b', sole: '#221d1a', shade: '#2e2724', lace: '#221d1a' },
    cloth: { hem: .8, sleeve: .6, flap: .6 }, acc: {}, over: {}, lw: LW
  };
  // Research [2], the split's other participant (reappraisal, right): a man in his fifties, grey hair, an ochre jumper.
  CAST.p3 = {
    id: 's04_p3', name: 'Participant (reframe)', role: 'Brain Dose Short 04', ep: 1, seed: 263, expr: 'neutral',
    head: 64, neck: 22, neckW: 25, torso: 184, leg: 316, arm: 284, ankle: 23, hipW: 24, shW: 50, hand: 70, shoe: 110,
    body: { hip: 50, waist: 48, chest: 50, sh: 50, belly: 10 },
    legW: { thigh: 44, knee: 30, calf: 32, ankle: 19 }, armW: { up: 27, el: 23, fo: 25, wr: 19 },
    skin: '#b97c55', face: { nose: 'bulb', ear: 1, brow: 1, eyeY: -.54 },
    hair: { type: 'side', color: '#9a948c' },
    top: { type: 'jumper', color: C.ochre, band: C.cream, ease: 12, long: .06 },
    bottom: { type: 'wide', color: '#3b3a42', w: [58, 50, 48], cuff: 0, lines: '#29282e' },
    socks: { color: '#3b3a42', h: .1 },
    shoes: { type: 'lace', color: '#4a3f3a', sole: '#2e2724', shade: '#3a312d', lace: '#2e2724' },
    acc: {}, over: {}, lw: LW
  };
  // City passers-by: five simple figures on the lighter 2.2 px line (Short 03's clerks' weight), a touch toy (bigger
  // heads, shorter legs) so they read at scale .45-.7. No logos, no region-specific dress, no terracotta on them (the
  // sphere is the only terracotta in the street).
  const CITY = { ep: 1, expr: 'neutral', over: {}, lw: LW_CITY, head: 70, neck: 14, ankle: 20, hand: 66, shoe: 96, role: 'Brain Dose Short 04',
    socks: { color: '#3a3430', h: .1 }, shoes: { type: 'lace', color: '#3a312d', sole: '#221d1a', shade: '#2e2724', lace: '#221d1a' } };
  CAST.city_a = merge(CITY, { id: 's04_city_a', name: 'Passer-by A (older, brown cardigan)', seed: 233, torso: 160, leg: 232, arm: 226, hipW: 24, shW: 46,
    body: { hip: 52, waist: 52, chest: 54, sh: 48, belly: 20 }, legW: { thigh: 40, knee: 29, calf: 30, ankle: 19 }, armW: { up: 26, el: 22, fo: 24, wr: 18 },
    skin: '#e6ad86', face: { nose: 'bulb', ear: 1, brow: 1 }, hair: { type: 'crew', color: '#cfc6b6' },
    top: { type: 'cardigan', color: C.umber, armShade: '#6a4d3a', inner: C.paper, sleeve: .94, ease: 10, hem: -.14, buttons: C.cream, pocket: 1 },
    bottom: { type: 'wide', color: '#3f4a5a', w: [54, 48, 46], cuff: 0 } });
  CAST.city_b = merge(CITY, { id: 's04_city_b', name: 'Passer-by B (tall, slate coat)', seed: 239, head: 66, neck: 20, torso: 178, leg: 270, arm: 252, hipW: 20, shW: 42,
    body: { hip: 42, waist: 36, chest: 40, sh: 42, bust: 7 }, legW: { thigh: 34, knee: 25, calf: 26, ankle: 16 }, armW: { up: 22, el: 18, fo: 20, wr: 16 },
    skin: '#7a4a33', face: { nose: 'long', ear: 0, brow: 1, lash: 1 }, hair: { type: 'long', color: '#1d1512' },
    top: { type: 'cardigan', color: C.slate, inner: C.cream, sleeve: 1, ease: 10, hem: -.30, buttons: '#3f5670', pocket: 0 },
    bottom: { type: 'wide', color: '#2f3340', w: [46, 40, 38], cuff: 0 } });
  CAST.city_c = merge(CITY, { id: 's04_city_c', name: 'Passer-by C (young, mint)', seed: 241, torso: 166, leg: 248, arm: 236, hipW: 22, shW: 44,
    body: { hip: 42, waist: 38, chest: 44, sh: 44 }, legW: { thigh: 36, knee: 26, calf: 28, ankle: 17 }, armW: { up: 24, el: 20, fo: 22, wr: 17 },
    skin: '#5e3a28', face: { nose: 'button', ear: 1, brow: 1 }, hair: { type: 'hightop', color: '#1a1310' },
    top: { type: 'shirt', color: C.mint, sleeve: .5, roll: 1, ease: 10 },
    bottom: { type: 'wide', color: C.forest, w: [48, 42, 40], cuff: 1 } });
  CAST.city_d = merge(CITY, { id: 's04_city_d', name: 'Passer-by D (small, cream)', seed: 251, head: 70, torso: 146, leg: 214, arm: 208, hipW: 20, shW: 38,
    body: { hip: 42, waist: 36, chest: 40, sh: 38, bust: 8 }, legW: { thigh: 34, knee: 25, calf: 26, ankle: 16 }, armW: { up: 22, el: 18, fo: 20, wr: 15 },
    skin: '#f0c4a0', face: { nose: 'pointy', ear: 0, brow: 1, lash: 1 }, hair: { type: 'side', color: '#8a3d26' },
    top: { type: 'jumper', color: C.cream, band: C.teal, ease: 12, long: .08 },
    bottom: { type: 'wide', color: C.teal, w: [46, 40, 38], crop: .92, cuff: 1 } });
  CAST.city_e = merge(CITY, { id: 's04_city_e', name: 'Passer-by E (forest hoodie)', seed: 257, head: 68, torso: 164, leg: 252, arm: 240, hipW: 22, shW: 46,
    body: { hip: 44, waist: 40, chest: 46, sh: 46 }, legW: { thigh: 38, knee: 27, calf: 28, ankle: 17 }, armW: { up: 24, el: 20, fo: 22, wr: 17 },
    skin: '#b07850', face: { nose: 'long', ear: 1, brow: 1 }, hair: { type: 'afro', color: '#231a17' },
    top: { type: 'hoodie', color: C.forest, low: -.5, ease: 20 },
    bottom: { type: 'wide', color: '#4a4a52', w: [50, 44, 42], cuff: 0 } });
  const CITYS = ['city_a', 'city_b', 'city_c', 'city_d', 'city_e'];
  // how far in front of the spine the sphere's back sits (px at scale 1): the body's front surface at the belly
  const FRONT = { sam: 34, s04_visitor: 30, s04_city_a: 36, s04_city_b: 24, s04_city_c: 26, s04_city_d: 24, s04_city_e: 28, s04_p1: 30, s04_p1b: 30, s04_p2: 30, s04_p3: 34 };

  // ---- banned colours, refused at load: shoe yellow #F8CC00 (within 40 per channel), the lavender family (#B7A6E3,
  //      #E4DCF6, #8F7CC2; within 28 and purple: bluer than green and no less red, so paper, cream and slate pass) and
  //      the phone's glow #86CFEA (28)
  const BANNED = [['#F8CC00', 40, 'shoe yellow'], ['#B7A6E3', 28, 'lavender', 1], ['#E4DCF6', 28, 'lavender pale', 1], ['#8F7CC2', 28, 'lavender deep', 1], ['#86CFEA', 28, 'glow blue']];
  function bannedOf(v) {
    if (typeof v !== 'string' || !/^#[0-9a-f]{6}$/i.test(v)) return null;
    const n = parseInt(v.slice(1), 16), r = n >> 16, gg = (n >> 8) & 255, b = n & 255;
    for (const [h, tol, name, lav] of BANNED) {
      const m = parseInt(h.slice(1), 16);
      if (Math.max(Math.abs(r - (m >> 16)), Math.abs(gg - ((m >> 8) & 255)), Math.abs(b - (m & 255))) <= tol && (!lav || (b - gg >= 10 && r >= gg))) return name;
    }
    return null;
  }
  function guard(v, at) {
    const bad = bannedOf(v);
    if (bad) throw new Error('short04 people.js: ' + at + ' ' + v + ' is ' + bad + ' (banned in Short 04)');
    if (v && typeof v === 'object') for (const k in v) guard(v[k], at + '.' + k);
  }
  const castOf = who => typeof who === 'string' ? (CAST[who] || POPP.cast[who]) : who;

  // ================================================================== staging (the director's marks, REQUESTS.md 2026-12-14)
  // page px at rest (1080 x 1920). Hand targets and sphere points are baked from these as offsets from each figure's
  // own mark (ap: px at scale 1, +x = facing), so a figure drawn elsewhere carries them along; opts.aims wins.
  const STG = {
    // TEA / ALONE / PAYOFF: Sam seated (seat top (250, 1345), floor 1560, scale 1.5); the sphere in his lap (405, 1182) r 136;
    // the visitor's (r 160) handed over at (610, 864) (v2: was 1010, over the cup); set down at (822, 1050) (Sets' rest; v2: the
    // set-down sits any sphereR on the top at aims.rest's x); the cup's saucer on the top at x 600
    tea: { sam: { seat: { x: 250, y: 1345, floor: 1560 }, scale: 1.5, facing: 1 }, table: { top: 1190, x0: 360, x1: 960, ped: 715 },
      cup: [600, 1190], handle: [534, 1132], lap: [405, 1182], give: [610, 864], rest: [822, 1050],
      visitor: { x: 860, y: 1560, scale: 1.5, facing: -1, enter: 1170 }, sphereVis: 160, sphereSam: 136, sphereRest: 140,
      // Sets' cup (s 1.15 at x 600): its x-span (saucer 524-676, handle 530) and rim y 1098; its steam x 566-634, up to
      // y 971. clear = the keep-out every sphere over the table stays above: the rim less 72 px (the author's note asks
      // 60 or more, v2)
      cupSpan: [522, 678], rim: 1098, steam: { x0: 566, x1: 634, top: 971 }, lift: 72 },
    // the machine: belt top 1300; Sam on it (360, 1300) scale 1.15, his sphere (472, 838) r 108; the replays (r 100) stop at
    // x 700 (from 1220) and hand over at (495, 870); he steps down and left to (-20, 1580), scale 1.3; the heap behind the belt
    belt: { top: 1300, sam: { x: 360, y: 1300, scale: 1.15, facing: 1 }, held: [472, 838], sphere: 108,
      replay: { x: 700, y: 1300, scale: 1.15, facing: -1, from: 1220, give: [495, 870], sphere: 100 },
      floor: { x: -20, y: 1580, scale: 1.3, facing: 1 }, heap: [860, 1286] },
    door: { x0: 850, x1: 1050, y0: 520, y1: 1560, handle: [870, 1040] },   // Sets' anchors.door.handleShut
    // research [1]: side-on at desks (x 90-640), scale 1: A seat top (190, 950) desk 832; B (190, 1400) desk 1282; feet 200 below
    research1: { scale: 1, seats: [{ x: 190, y: 950 }, { x: 190, y: 1400 }], desks: [832, 1282], screens: [[770, 640], [770, 1090]], feet: 200 },
    // research [2]: seat top (250, 1380) desk 1262 scale 1 (before the page's 840 px pan); the memory frame (600, 760) above
    // right; the split at scale .7: seats (200, 1340) / (650, 1340), desk tops 1257
    research2: { scale: 1, seat: { x: 250, y: 1380 }, desk: 1262, frame: [600, 760], feet: 200,
      split: { scale: .7, left: { x: 200, y: 1340 }, right: { x: 650, y: 1340 }, desk: 1257 } },
    // the street: near x 175 / 520 / 860 at .84 (ground 1420, sphere r 48); far x 330 / 640 at .5 (ground 1120, r 30)
    city: { ground: 1420, near: .84, nearX: [175, 520, 860], far: .5, farGround: 1120, farX: [330, 640], sphere: 48, sphereFar: 30, gap: 345 }
  };
  const seatMark = (ch, seat, scale, facing) => [seat.x + .06 * ch.leg * scale * facing,
    seat.floor != null ? seat.floor : seat.y + (ch.leg * .48 + ch.ankle - ch.legW.thigh * .5) * scale];
  const waistMark = (ch, waist, root, scale, facing) => [waist[0] - root[0] * ch.leg * scale * facing, waist[1] - (root[1] * ch.leg - ch.ankle) * scale];
  const apOf = (mark, scale, facing, p) => [(p[0] - mark[0]) / (scale * facing), (p[1] - mark[1]) / scale];
  const SAM_TEA = seatMark(POPP.cast.sam, STG.tea.sam.seat, 1.5, 1);
  const VIS_TEA = [STG.tea.visitor.x, STG.tea.visitor.y];
  // the tea hooks' default keep-out (aims.clear): {x0, x1, y} page px; a sphere on a key marked clr keeps its lower
  // edge at or above y wherever its disc overlaps x0..x1 (its centre only moves up; the hands follow it)
  const CLEAR_TEA = { x0: STG.tea.cupSpan[0], x1: STG.tea.cupSpan[1], y: STG.tea.rim - STG.tea.lift };
  const STEAM_TEA = { x0: STG.tea.steam.x0, x1: STG.tea.steam.x1, y: STG.tea.steam.top - 12 };   // the steam, 12 px of air over it
  const clearOf = v => !v ? null : Array.isArray(v) ? { x0: v[0], x1: v[1], y: v[2] } : v;
  // the highest centre y a disc of radius r at x may have and stay above the keep-out box b
  function keepOutY(x, r, b) {
    const dx = x < b.x0 ? b.x0 - x : x > b.x1 ? x - b.x1 : 0;
    return dx >= r ? Infinity : b.y - Math.sqrt(r * r - dx * dx);
  }

  // ================================================================== the sphere hold
  // A key's sph = {s, d, push, lap, at, ap, apd, mix, sq, F: hand, B: hand}: the sphere's centre sits on the body: the
  // spine point s (0 = pelvis, 1 = chest) pushed forward by FRONT + r + push (px at scale 1), plus d [dx, dy] (px);
  // lap: true keeps it resting on the thighs (seated). at names a page target (opts.aims[at], page px; else ap, px at
  // scale 1 from the mark, +x = facing; apd offsets it) and mix (default 1) blends the centre from the body hold to it
  // (a hand-over, a set-down). A hand {a, fd, s, splay, inset, k}: the palm on the surface at angle a (deg; 0 = forward,
  // 90 = down), the fingers along it (fd -1: toward the front from below, +1: from above; default by the half). A hand
  // left out is not on it (the key's own arm). sq = the sphere's squash [sx, sy] for the draw call. The radius is SR at
  // scale 1, or opts.sphereR (page px); the hands follow it.
  function bodyFrame(ch, p, env) {
    const L = ch.leg, T = ch.torso * (p.tst || 1), rn = p.root || [0, -.97];
    const root = p.seat && env.seatH != null ? [rn[0] * L, -env.seatH - ch.legW.thigh * .5 + (rn[1] || 0) * L] : [rn[0] * L, rn[1] * L - ch.ankle];
    const lean = (p.lean || 0) * D2R, lt = lean + (p.bend || 0) * D2R;
    const up = [Math.sin(lean), -Math.cos(lean)], upT = [Math.sin(lt), -Math.cos(lt)], fw = [Math.cos(lt), Math.sin(lt)];
    const chest = p.bend ? add(add(root, mul(up, T * .5)), mul(upT, T * .5)) : add(root, mul(up, T));
    return { root, chest, fw, spine: s => lerp2(root, chest, s), lapY: p.seat && env.seatH != null ? -env.seatH - ch.legW.thigh * 1.05 : null };
  }
  // a shoulder joint as POPP's skeleton places it (no arch; px at scale 1 from the mark), for elbow targets (hand.el)
  function shoulderOf(ch, p, env, sd) {
    const bf = bodyFrame(ch, p, env), T = ch.torso * (p.tst || 1), lt = ((p.lean || 0) + (p.bend || 0)) * D2R, tk = p.tuck || 0, turn = p.turn == null ? .2 : p.turn;
    const upT = [Math.sin(lt), -Math.cos(lt)], tl = (p.tilt || 0) * D2R, fw = [Math.cos(lt), Math.sin(lt)];
    const sa = [fw[0] * Math.cos(tl) - fw[1] * Math.sin(tl), fw[0] * Math.sin(tl) + fw[1] * Math.cos(tl)];
    const sA = p.shrug || 0, shr = (sA > .4 ? .4 + (sA - .4) * .12 : sA) * .17 * T, sk = ch.shW * (1 - .78 * turn) * (1 - .24 * tk);
    const shC = add(bf.spine(.92), mul(upT, shr - tk * .035 * T));
    return sd === 'F' ? add(shC, mul(sa, sk * .92)) : sub(shC, mul(sa, sk));
  }
  // the drawn frame of a key: what POPP does to the skeleton (skew, then sq, then air)
  function drawT(ch, p, env) {
    const py = p.seat && env.seatH != null ? -env.seatH : 0, tk = p.skew ? Math.tan(p.skew * D2R) : 0, sq = p.sq || [1, 1], air = (p.air || 0) * ch.leg;
    return v => { let x = v[0] - tk * (v[1] - py), y = v[1]; x *= sq[0]; y = py + (y - py) * sq[1]; return [x, y - air]; };
  }
  // the seat geometry of a seated key, as POPP.figure works it out
  function seatEnv(ch, o, scale, facing) {
    const st = o.seat, env = {};
    let ox = o.x || 0, oy = o.y || 0;
    if (isObj(st)) {
      if (o.y == null) oy = st.floor != null ? st.floor : st.y + (ch.leg * .48 + ch.ankle - ch.legW.thigh * .5) * scale;
      if (o.x == null) ox = st.x + .06 * ch.leg * scale * facing;
      env.seatH = (oy - st.y) / scale;
    } else env.seatH = typeof st === 'number' ? st / scale : ch.leg * .48 + ch.ankle - ch.legW.thigh * .5;
    return { env, ox, oy };
  }
  const tagPt = (o, tag) => tag ? P2((o.aims || {})[tag]) : null;
  // the radius (px at scale 1): a key may name one (R: 'give' | 'stack' -> opts.radii[R], page px), else opts.sphereR
  // (page px), else SR. (v2: the set-down no longer names one: it draws opts.sphereR on every drawing.)
  const radiusOf = (o, R, scale) => R && o.radii && o.radii[R] != null ? o.radii[R] / scale : o.sphereR ? o.sphereR / scale : SR;
  // the keep-outs a key marked clr stays above: 1 = aims.clear (the cup less 60 px), 2 = also aims.steam (the steam)
  function keepOuts(o, lv) {
    const a = o.aims || {}, out = [], cb = clearOf(a.clear), sb = lv > 1 ? clearOf(a.steam) : null;
    if (cb) out.push(cb); if (sb) out.push(sb);
    return out;
  }
  // a key's page target for the sphere's centre (page px), for the drawn radius rp:
  //   'rest'  sits it ON opts.table.top at aims.rest's x (any radius lands on the top; with no table, aims.rest as given);
  //           sph.up (page px) holds it that far above
  //   'over'  the top of the set-down's arc: aims.over if given, else at u (default .35) of the way from aims.lap to
  //           aims.rest, as low as the keep-outs (cup and steam) allow, less sph.up
  //   others  opts.aims[tag]
  function sphereTarget(o, sph, rp) {
    const tag = sph.at, p = tagPt(o, tag), up = sph.up || 0;
    if (tag === 'rest' && p) {
      const top = isObj(o.table) && o.table.top != null ? o.table.top : null;
      return [p[0], (top != null ? top - rp : p[1]) - up];
    }
    if (tag === 'over' && !p) {
      const rest = tagPt(o, 'rest'), lap = tagPt(o, 'lap'), bx = keepOuts(o, 2);
      if (!rest || !lap || !bx.length) return null;
      const x = lerp(lap[0], rest[0], sph.u == null ? .35 : sph.u);
      return [x, Math.min(...bx.map(b => keepOutY(x, rp, b))) - up];
    }
    return p;
  }
  // -> {c (ground frame, px at scale 1 from the mark), r, sq, F, B, pF, pB}; the hands as POPP arm keys (at 'aim')
  function sphereHold(ch, p, env, sph, o, mark, scale, facing) {
    const r = radiusOf(o, sph.R, scale);
    const bf = bodyFrame(ch, p, env), dT = drawT(ch, p, env);
    const s = sph.s == null ? .45 : sph.s, d = sph.d || [0, 0];
    const body = rr => {
      const q = add(bf.spine(s), mul(bf.fw, (FRONT[ch.id] || 30) + rr + (sph.push || 0)));
      if (sph.lap && bf.lapY != null) q[1] = Math.min(q[1], bf.lapY - rr);
      return dT(q);
    };
    let c = body(r);
    if (sph.at || sph.ap) {
      const pg = sphereTarget(o, sph, r * scale);
      let tl = pg ? apOf(mark, scale, facing, pg) : sph.ap;
      // the lap: aims.lap is the centre for a sphere of o.lapR (page px); another radius sits where the body hold puts
      // it (on the thighs, against the belly): the target moves with the body hold's change
      if (tl && sph.at === 'lap' && o.lapR) tl = add(tl, sub(body(r), body(o.lapR / scale)));
      if (tl) c = lerp2(c, add(tl, sph.apd || [0, 0]), sph.mix == null ? 1 : sph.mix);
      // never out of reach: the centre is kept within an arm (and half the sphere) of the shoulders; not on the
      // table's rest spot (DOWN lands exactly there, at any radius: the pose leans and rises to it)
      const sh = dT(bf.chest), v = sub(c, sh), dv = Math.hypot(v[0], v[1]), mx = ch.arm * .9 + r * .55;
      if (dv > mx && sph.at !== 'rest') c = add(sh, mul(v, mx / dv));
    }
    c = add(c, d);
    // the keep-outs (the tea table's cup and steam): the centre moves up so the lower edge clears them; sph.out (share
    // of that lift) also carries it forward, away from the body (held up and out over the table, clear of the face).
    // Not when it is down on the table (at 'rest' with no up): it sits on the top at aims.rest's x, as the page placed it
    if (sph.clr && !(sph.at === 'rest' && !sph.up)) {
      const bx = keepOuts(o, sph.clr);
      if (bx.length) {
        const y0 = mark[1] + c[1] * scale, yAt = cc => Math.min(y0, ...bx.map(b => keepOutY(mark[0] + cc[0] * scale * facing, r * scale, b)));
        let y = yAt(c);
        if (y < y0 && sph.out) { c = [c[0] + sph.out * (y0 - y) / scale, c[1]]; y = Math.min(y, yAt(c)); }
        if (y < y0) c = [c[0], (y - mark[1]) / scale];
      }
    }
    // the hands too: a palm over a keep-out (a third of a hand either side) and less than most of a hand above it slides
    // round the sphere, away from the table (so the fingers stay above the sphere's lower edge)
    let sp = sph;
    const bxH = sph.clr ? keepOuts(o, sph.clr) : [];
    if (bxH.length) {
      const mx = ch.hand * scale * .35, my = ch.hand * scale * .8;
      const inside = (a, q) => {
        const n = [Math.cos(a * D2R), Math.sin(a * D2R)], P = add(c, mul(n, r + (q.inset != null ? q.inset : (q.ins || 0) * r)));
        const x = mark[0] + P[0] * scale * facing, y = mark[1] + P[1] * scale;
        return bxH.some(b => x > b.x0 - mx && x < b.x1 + mx && y > b.y - my);
      };
      for (const sd of ['F', 'B']) {
        const q = sph[sd]; if (!q) continue;
        let a = ((q.a + 180) % 360 + 360) % 360 - 180, i = 0; const dir = a > -90 && a <= 90 ? -1 : 1;
        while (i < 40 && inside(a, q)) { a += dir * 3; i++; }
        if (i) sp = Object.assign({}, sp, { [sd]: Object.assign({}, q, { a }) });
      }
    }
    return Object.assign({ c, r, sq: sph.sq || null }, elbows(handsOn(c, r, sp), sp, ch, p, env, o, mark, scale, facing));
  }
  // hand.el [dx, dy]: the elbow placed at aims.steam's top-left corner + [dx, dy] (page px), so the arm reaches OVER
  // the cup's steam (POPP's elbow override k, from the shoulder); no aims.steam = POPP's own elbow
  function elbows(hs, spec, ch, p, env, o, mark, scale, facing) {
    const sb = clearOf((o.aims || {}).steam);
    for (const sd of ['F', 'B']) {
      const q = spec[sd]; if (!q || !q.el || !hs[sd] || !sb) continue;
      const e = apOf(mark, scale, facing, [sb.x0 + q.el[0], sb.y + q.el[1]]), sh = shoulderOf(ch, p, env, sd);
      hs[sd].k = [(e[0] - sh[0]) / ch.arm, (e[1] - sh[1]) / ch.arm];
    }
    return hs;
  }
  function handsOn(c, r, sph) {
    const out = {};
    for (const sd of ['F', 'B']) {
      const q = sph[sd]; if (!q) continue;
      const a = q.a * D2R, n = [Math.cos(a), Math.sin(a)], fd = q.fd != null ? q.fd : (q.a > 0 ? -1 : 1);
      const ra = q.a + fd * 90 + (q.rr || 0), u = [Math.cos(ra * D2R), Math.sin(ra * D2R)];
      const P = add(c, mul(n, r + (q.inset != null ? q.inset : (q.ins || 0) * r)));   // ins: the inset as a share of r
      const ao = sub(mul(n, .10), mul(u, .30));   // the palm's centre (.3 hand along it) just outside the surface
      out[sd] = Object.assign({ at: 'aim', ap: P, ao, ra, hi: 'aim', s: q.s || 'relax', b: q.b == null ? -1 : q.b, r: 0, z: q.z || 'front' },
        q.splay ? { splay: q.splay } : {}, q.k ? { k: q.k } : {}, q.st ? { st: q.st } : {});
      out['p' + sd] = P;
    }
    return out;
  }

  // ================================================================== poses
  const NEW = {}, REL = {}, LOOPF = {}, CUPHELD = {};

  // ---- the faces of anger: a key's anger (0-1) / calm / gaze / blink / mouth go to the overlay (see faceOverlay)
  const ANG = a => ({ shrug: .42 * a, tuck: .4 - .3 * a, head: { tilt: 8 + 6 * a, dx: .03 + .02 * a }, anger: a });
  const ANGS = a => ({ shrug: .42 * a, tuck: .4 - .3 * a, head: { tilt: 4 + 2 * a, dx: .03 }, anger: a });   // seated: the chin stays up over the sphere

  // ---- Sam, standing (facing +1). SAM1 = stand_v2 0, his upright idle. The hold: the sphere against his belly, the near
  // forearm under it (the hand cupping its lower front), the far hand over its upper front (behind it: the fingers show
  // past the rim). Heavy: he leans back a touch to carry it.
  const SAM1 = KEY('stand_v2', 0);
  const HOLD = { s: .40, push: -8, F: { a: 62 }, B: { a: -36 } };
  const SH = (x2, h2) => X(SAM1, X({ turn: .34, tuck: .4, lean: -3, root: [0, -.978], head: { tilt: 8, dx: .03 }, expr: 'neutral', anger: 0, sph: X(HOLD, h2 || {}) }, x2));
  NEW.s04_sam_hold_stand = { loop: true, follow: true, keys: [
    SH(X(ANG(1), { lean: 0, fr: 8 })),
    SH(X(ANG(1), { lean: 0, tst: 1.012, shrug: .45, head: { tilt: 15 }, fr: 8 }), { d: [0, -2] })] };
  // the conveyor: on the moving belt, holding it, angry; the belt judders him (2 drawings, on 2s)
  NEW.s04_sam_conveyor = { loop: true, follow: true, keys: [
    SH(X(ANG(1), { lean: 0, fr: 1 })),
    SH(X(ANG(1), { lean: 0, root: [0, -.972], sq: [1.01, .99], head: { tilt: 15 }, fr: 1 }), { d: [0, 2] })] };
  // the stack: a replay pushes a second sphere at him; he takes it on top of the one he holds; it rolls back over his
  // shoulder and off behind him. sph2 = the second sphere: p [u, v] in radii from the first's centre (+u = facing), z
  // 'front' | 'back' (drawn behind him), or at 'stack' (opts.aims.stack: where the replay holds it; mix). 6 drawings a
  // pass; passDrawings(n) picks the drawings for a 4..12-drawing pass.
  // R 'stack' = the replays' sphere (radii.stack, r 100 on the belt). hp: with opts.aims.heap (page px: the heap behind the
  // belt) the drawings after ON TOP send it there instead, along an arc (hp = how far along).
  const S2 = (p, z, x2) => Object.assign({ p, z: z || 'front', R: 'stack' }, x2);
  NEW.s04_sam_receive_stack = { loop: true, follow: true, keys: [
    SH(X(ANG(1), { lean: 0, fr: 1, sph2: S2([1.15, -1.55], 'front', { at: 'stack', mix: 1 }) })),                                                     // 0 it comes at him (the replay's hands)
    SH(X(ANG(1), { lean: -6, sq: [1.02, .98], head: { tilt: 2, dx: .01 }, expr: 'notice', anger: .9, fr: 1, sph2: S2([.30, -1.98], 'front', { sq: [1.05, .95] }) }), { d: [0, 6] }),   // 1 ON TOP: the weight (contact)
    SH(X(ANG(1), { lean: -9, head: { tilt: 22, dx: .05 }, shrug: .6, fr: 1, sph2: S2([-.36, -1.95], 'back', { hp: .3 }) }), { d: [0, 4] }),                       // 2 it teeters back: he ducks
    SH(X(ANG(1), { lean: -4, head: { tilt: 24, dx: .05 }, shrug: .62, fr: 1, sph2: S2([-1.15, -1.55], 'back', { hp: .55 }) }), { d: [0, 2] }),                      // 3 over the shoulder (behind him)
    SH(X(ANG(1), { lean: 2, head: { tilt: 18 }, fr: 1, sph2: S2([-2.0, -.55], 'back', { hp: .8 }) })),                                                               // 4 down behind his back
    SH(X(ANG(1), { lean: 0, head: { tilt: 14 }, fr: 1, sph2: S2([-2.7, .55], 'back', { hp: 1, sq: [1.08, .92] }) }))] };                                        // 5 off the belt (lands), he straightens
  const STACK_PASS = { 4: [0, 1, 3, 5], 5: [0, 1, 2, 3, 5], 6: [0, 1, 2, 3, 4, 5], 8: [0, 0, 1, 1, 2, 3, 4, 5], 10: [0, 0, 1, 1, 1, 2, 2, 3, 4, 5], 12: [0, 0, 1, 1, 1, 2, 2, 3, 3, 4, 4, 5] };
  const passDrawings = n => (STACK_PASS[n] || STACK_PASS[n <= 4 ? 4 : n >= 12 ? 12 : [5, 6, 8, 10, 12].find(m => m >= n)]).slice();
  // stepping off the belt: drop {B, F, R} = how far each foot and the root have gone from the belt to opts.to (the landing
  // mark, page px; default STG: (200, 1480)); 0 = on the belt, 1 = landed. The near foot first. The anger eases off.
  const DROP = (b, f, r) => ({ drop: { B: b, F: f, R: r } });
  NEW.s04_sam_step_off = { loop: false, follow: true, hero: 3, keys: [
    SH(X(ANG(1), X(DROP(0, 0, 0), { lean: 0, fr: 3 }))),
    SH(X(ANG(.9), X(DROP(0, .15, .05), { root: [0, -.95], lean: 3, lB: lg(-.10, 0, -2), lF: lg(.10, -.12, 24, 1), head: { tilt: 20 }, fr: 2 }))),       // 1 looks down: the near foot lifts
    SH(X(ANG(.7), X(DROP(0, .55, .35), { root: [.02, -.90], lean: 6, lB: lg(-.08, 0, 10, 1), lF: lg(.12, -.04, 8), head: { tilt: 18 }, fr: 2 }))),     // 2 reaching down (the far knee bends)
    SH(X(ANG(.5), X(DROP(.2, 1, .85), { root: [.02, -.93], lean: 3, sq: [1.03, .97], lB: lg(-.10, -.10, 30), lF: lg(.10, 0, 0), head: { tilt: 10 }, fr: 2 }), { d: [0, 6] })),   // 3 lands: a small squash
    SH(X(ANG(.3), X(DROP(.8, 1, 1), { root: [0, -.965], lB: lg(-.06, -.08, 30), lF: lg(.10, 0, 0), head: { tilt: 6 }, fr: 2 }))),                     // 4 the far foot follows
    SH(X(ANG(.2), X(DROP(1, 1, 1), { root: [0, -.978], lB: lg(-.13, 0, -2), lF: lg(.11, 0, 3), head: { tilt: 6 }, fr: 6, settle: 1 })))] };           // 5 off, standing
  // watching from the side (beside the belt): calm and observant, the sphere held lower and looser (not let go), the head
  // turned up toward the belt, the eye on the replay. Not a smile: level brows, a flat mouth. observe = coming to it;
  // watch_belt = the brief active hold (a blink, one small breath).
  const OB = (x2, h2) => SH(X({ shrug: -.04, tuck: .7, lean: -1, root: [0, -.982], head: { tilt: -4, dx: .02 }, expr: 'neutral', anger: 0, calm: 1, gaze: [.7, -.5] }, x2),
    X({ s: .26, push: -6, F: { a: 70 }, B: { a: -30 } }, h2 || {}));
  NEW.s04_sam_observe = { loop: false, follow: true, hero: 2, keys: [
    OB({ head: { tilt: 8 }, gaze: [.6, .2], calm: 0, anger: .2, fr: 3 }),
    OB({ head: { tilt: 0 }, gaze: [.7, -.3], fr: 2 }),                                               // the head comes up
    OB({ head: { tilt: -4 }, lean: -2, fr: 8, settle: 1 })] };                                        // watching
  NEW.s04_sam_watch_belt = { loop: true, follow: true, keys: [
    OB({ fr: 6 }),
    OB({ tst: 1.006, fr: 2 }, { d: [0, -1] }),
    OB({ tst: 1.012, shrug: -.02, head: { tilt: -5 }, fr: 6 }, { d: [0, -2] }),                       // the breath in
    OB({ tst: 1.012, shrug: -.02, head: { tilt: -5 }, blink: 1, fr: 1 }, { d: [0, -2] }),
    OB({ tst: 1.012, shrug: -.02, head: { tilt: -5 }, blink: 2, fr: 1 }, { d: [0, -2] }),
    OB({ tst: 1.006, head: { tilt: -4 }, blink: 1, fr: 1 }, { d: [0, -1] }),
    OB({ fr: 7 })] };

  // ---- Sam, seated at the tea table (facing +1; opts.seat = the chair's seat top {x, y, floor}, opts.table = {top, dx}).
  // A small table ahead of him; the cup sits on it (Sets' cup); his near hand rests by its handle (aims.handle). During
  // the sip the cup is in his hand: info.cupHeld is true on those drawings, and the cup is drawn by opts.cup(g, a) (default
  // Sets' cupInHand: a = {x, y, tilt, s, handle, slosh, facing}) or POPP's teacup (the stand-in).
  const SB0 = { seat: 1, turn: .35, root: [-.06, 0], legs: 'FB', lF: lg(.40, 0, -6, 1), lB: lg(.47, 0, 4, 1, { r: .7 }) };
  const FORE = x => Math.min(.46, Math.max(.16, .16 + .8 * (x + .3)));
  const ON = (x, y, s, r, z, x2) => am(0, 0, s || 'relax', 1, r == null ? -6 : r, z || 'front', Object.assign({ tb: [x, y], tk: [x - FORE(x), y + .03], fl: 0 }, x2));
  const LAPB = { kn: 'F', ko: [-1.1, -.30], s: 'relax', b: -1, r: -10, z: 'back' };   // the far hand resting on his thigh
  const LAPF = { kn: 'F', ko: [-.6, -.42], s: 'relax', b: -1, r: -14, z: 'front' };   // the near hand on his thigh
  // both hands round the cup: the near one at its handle (aims.handle), the far one behind it at its foot (aims.cup = the
  // saucer's base on the table top, page px)
  const BYCUP = (x2) => ON(.30, -.03, 'relax', -4, 'front', Object.assign({ tag: 'handle', td: [-14, 8] }, x2));
  const CUPB = (x2) => ON(.36, -.03, 'relax', -4, 'back', Object.assign({ tag: 'cup', td: [-30, -18] }, x2));
  const TBLB = ON(.12, -.03, 'relax', -6, 'back');                                       // the far hand flat on the table
  const ST0 = X(SB0, { lean: 6, tilt: 2, tuck: .5, head: { tilt: 4, dx: .03 }, expr: 'calm', mouth: 'soft', aF: BYCUP(), aB: CUPB() });
  NEW.s04_sam_tea = { loop: true, follow: true, keys: [X(ST0, { fr: 10 }), X(ST0, { tst: 1.01, head: { tilt: 6 }, fr: 10 })] };
  // the sip: the cup by its handle, up to the lips (at 'chin', as Short 02's sip), a sip, down.
  const SIPH = (ao, tilt, x2) => Object.assign({ at: 'chin', ao, s: 'grip', b: -1, r: 0, z: 'front', ra: 180, cupTilt: tilt }, x2);
  const GRIP = (x2) => ON(.30, -.075, 'grip', 0, 'front', Object.assign({ ra: 0, tag: 'handle' }, x2));   // on the handle, the cup on the top
  NEW.s04_sam_sip = { loop: false, follow: true, hero: 4, keys: [
    X(ST0, { fr: 3 }),                                                                               // 0 rest, by the cup
    X(ST0, { lean: 8, aF: GRIP(), fr: 2 }),                                                          // 1 takes the handle (the cup still on the table)
    X(ST0, { lean: 3, head: { tilt: 0 }, holdF: 'teacup', aF: am(.40, .30, 'grip', -1, 0, 'front', { ra: 0, cupTilt: 0 }), aB: LAPB, fr: 2 }),       // 2 lifts it
    X(ST0, { lean: 0, head: { tilt: -8 }, expr: 'serene', mouth: null, holdF: 'teacup', aF: SIPH([1.48, .10], -12), aB: LAPB, fr: 2 }),             // 3 at the lips
    X(ST0, { lean: -2, head: { tilt: -14 }, expr: 'serene', mouth: null, holdF: 'teacup', aF: SIPH([1.46, .12], -24), aB: LAPB, fr: 6 }),           // 4 the sip (held)
    X(ST0, { lean: 3, head: { tilt: -2 }, holdF: 'teacup', aF: am(.40, .30, 'grip', -1, 0, 'front', { ra: 0, cupTilt: 0 }), aB: LAPB, fr: 2 }),     // 5 down
    X(ST0, { lean: 8, aF: GRIP(), fr: 2 }),                                                          // 6 the cup back on the saucer
    X(ST0, { fr: 6, settle: 1 })] };                                                                 // 7 rest
  CUPHELD.s04_sam_sip = [2, 3, 4, 5];
  // the jostle: the sphere bumps the table, the cup rattles (Sets' cupJostle), he flinches on 1s, then looks up and
  // toward where it came from (screen right: the way he faces).
  NEW.s04_sam_jostle = { loop: false, follow: true, hero: 4, keys: [
    X(ST0, { fr: 2 }),
    X(ST0, { lean: 2, shrug: .28, tst: 1.03, head: { tilt: -4 }, expr: 'notice', mouth: null, aF: BYCUP({ td: [-44, -46], s: 'open', r: -24 }), aB: CUPB({ td: [-46, -40] }), ones: 2 }),   // 1 the bump: a flinch (1s)
    X(ST0, { lean: 4, shrug: .18, head: { tilt: 2 }, expr: 'notice', mouth: null, aF: BYCUP({ td: [-34, -14], s: 'open', r: -12 }), aB: CUPB({ td: [-40, -24] }), ones: 2 }),                // 2 back (1s)
    X(ST0, { lean: 5, shrug: .1, head: { tilt: 0 }, expr: 'notice', mouth: null, fr: 2 }),                                                                                                // 3 settling
    X(ST0, { lean: 2, shrug: .06, head: { tilt: -16, dx: .02 }, expr: 'notice', mouth: null, gaze: [.7, -.7], fr: 6, settle: 1 })] };                                                   // 4 looks up at it (held)
  // the receive, seated: the visitor's sphere into his arms. aims.give = its centre at the hand-over (page px; default
  // STG (610, 864), r 160 = radii.give; v2: above the cup). Drawing 2 = CONTACT (his hands on it, theirs still on it); 3 = the weight lands (1s): it drops
  // into his lap. Then anger_seat (the posture change) and hold_seat (ALONE).
  // the seated hold: in his lap (aims.lap; default the director's (405, 1182) from his tea mark), the near forearm under it,
  // the far hand over its top
  const LAP_SAM = apOf(SAM_TEA, 1.5, 1, STG.tea.lap);
  const SHS = (x2, h2) => X(SB0, X({ lean: 4, tilt: 2, tuck: .4, head: { tilt: 6, dx: .03 }, expr: 'neutral', anger: 0, holdF: null,
    aB: LAPB, sph: X({ s: .5, push: 16, lap: true, at: 'lap', ap: LAP_SAM, mix: 1, F: { a: 66 }, B: { a: -40 } }, h2 || {}) }, x2));
  const GIVE_SAM = apOf(SAM_TEA, 1.5, 1, STG.tea.give);
  NEW.s04_sam_receive_seat = { loop: false, follow: true, hero: 3, keys: [
    X(ST0, { lean: 2, head: { tilt: -16, dx: .02 }, expr: 'notice', mouth: null, gaze: [.7, -.7], aF: ON(.24, -.03, 'relax', -6), aB: TBLB, fr: 2 }),          // 0 the hands off the cup, looking up
    X(SB0, { lean: 4, tilt: 0, head: { tilt: -14 }, expr: 'notice', gaze: [.6, -.5], aF: am(.60, -.36, 'open', -1, -60, 'front', { splay: 1.2 }), aB: am(.54, -.30, 'open', -1, -70, 'front', { splay: 1.2 }), fr: 2 }),   // 1 the hands come up to it (above the cup's steam, clear of his face: v2)
    SHS({ lean: 10, head: { tilt: -14 }, expr: 'notice', gaze: [.5, -.5] }, { R: 'give', at: 'give', ap: GIVE_SAM, mix: 1, clr: 1, F: { a: 150, inset: -48, s: 'open', splay: 1.1 }, B: { a: -170, inset: -40, s: 'open', splay: 1.1 } }),   // 2 CONTACT (their sphere, r 160; over the cup, clear of it)
    SHS({ lean: 12, sq: [1.03, .96], shrug: -.1, tst: .96, head: { tilt: 18, dx: .04 }, expr: 'o', mouth: null, ones: 2 }, { d: [4, 14], sq: [1.04, .96], F: { a: 70 }, B: { a: -30 } }),   // 3 THE WEIGHT LANDS (1s)
    SHS({ lean: 8, sq: [1.01, .99], head: { tilt: 10 }, expr: 'notice', mouth: null, ones: 2 }, { d: [0, 4] }),                                                                                       // 4 rebound (1s)
    SHS({ fr: 6, settle: 1 })] };                                                                                                                                                                       // 5 holding it
  // the posture change as the anger arrives (quiet): shoulders up, brows down, the jaw set, the chin down into a stare
  NEW.s04_sam_anger_seat = { loop: false, follow: true, hero: 4, keys: [
    SHS(X(ANGS(0), { lean: 4, fr: 4 })),
    SHS(X(ANGS(.25), { lean: 4, fr: 3 })),
    SHS(X(ANGS(.55), { lean: 6, fr: 3 }), { d: [-2, -2] }),
    SHS(X(ANGS(.85), { lean: 7, fr: 3 }), { d: [-4, -4] }),
    SHS(X(ANGS(1), { lean: 7, fr: 8, settle: 1 }), { d: [-4, -4] })] };
  NEW.s04_sam_hold_seat = { loop: true, follow: true, keys: [
    SHS(X(ANGS(1), { lean: 7, fr: 8 }), { d: [-4, -4] }),
    SHS(X(ANGS(1), { lean: 7, tst: 1.012, shrug: .45, head: { tilt: 7 }, fr: 8 }), { d: [-4, -6] })] };
  // the payoff: he lifts it up and over the cup and sets it on the table, then both hands go back round the cup. Calm,
  // firm, no smile. Drawing 3 = DOWN (the cup's clink); release on 4. v2 (the author's note): one radius on every drawing
  // (opts.sphereR: no lap-to-rest change inside the pose); the arc goes ABOVE the cup and its steam: on 1 he rises a
  // little off the chair and lifts it over the cup (aims.over, or u .55 of the way from aims.lap to aims.rest, 40 px above
  // the lowest place clear of aims.clear and aims.steam), on 2 it is over the spot; from 2 to 4 his hands are on its
  // upper side and his elbows are set above the steam (aims.steam's corner + el), so his arms arch over it. aims.rest's x
  // is where it lands, sitting on opts.table.top whatever its radius (its centre at top - r).
  const REST_SAM = apOf(SAM_TEA, 1.5, 1, STG.tea.rest), OVER_SAM = apOf(SAM_TEA, 1.5, 1, [625, 813]);
  const SDH = (h2) => Object.assign({ lap: false, mix: 1, clr: 2 }, h2);
  const LEFT = { at: 'rest', ap: REST_SAM };
  const RISE = [.05, -.10];   // 1-4: he rises a little off the chair to reach over the cup (fol: the hem's lag kept off his skin)
  // over the steam: each elbow at the steam's top-left corner + el (page px), so the arm arches over it to the sphere
  const ELF = [48, -112], ELB = [62, -122];
  // letting go: each hand just off the sphere where it was left (a: the angle on it; inset: px at scale 1 off it)
  const LETGO = { F: { a: -134, inset: 22, s: 'open', splay: .7, b: 1, el: ELF }, B: { a: -104, inset: 26, s: 'open', splay: .7, b: 1, z: 'back', el: ELB } };
  NEW.s04_sam_set_down = { loop: false, follow: true, hero: 6, keys: [
    SHS({ anger: .4, lean: 6, fr: 3 }),                                                                                                     // 0 holding it (the anger mostly gone)
    SHS({ anger: .15, calm: 1, lean: 6, tst: 1.03, root: RISE, shrug: .1, head: { tilt: -4 }, gaze: [.5, -.6], fol: .4 },
      SDH({ at: 'over', ap: OVER_SAM, u: .55, up: 40, F: { a: 132, ins: -.10, b: -1, el: [-30, 0] }, B: { a: 172, ins: -.26, b: -1 } })),               // 1 lifts it up over the cup (clear of the cup and its steam)
    SHS({ anger: 0, calm: 1, lean: 10, tst: 1.03, root: RISE, shrug: .08, head: { tilt: 2 }, fol: 0 },
      SDH({ at: 'rest', ap: REST_SAM, up: 64, F: { a: -138, ins: -.06, b: 1, el: ELF }, B: { a: -106, ins: -.14, b: 1, el: ELB } })),      // 2 over the spot
    SHS({ anger: 0, calm: 1, lean: 13, tst: 1.03, root: RISE, head: { tilt: 4 }, fr: 3 },
      SDH({ at: 'rest', ap: REST_SAM, F: { a: -128, ins: -.04, b: 1, el: ELF }, B: { a: -98, ins: -.12, b: 1, el: ELB } })),               // 3 DOWN: sitting on the top (clink)
    X(SB0, { calm: 1, lean: 10, tilt: 2, tst: 1.02, root: RISE, head: { tilt: 4 }, expr: 'neutral', sphLeft: LEFT, letgo: LETGO, fr: 2 }),   // 4 lets go: the hands just off it
    X(ST0, { calm: 1, mouth: null, lean: 8, head: { tilt: 4 }, sphLeft: LEFT, aF: BYCUP({ td: [-24, -10], s: 'open' }), aB: CUPB({ td: [-40, -30] }), fol: 0, fr: 3 }),   // 5 the hands come back to the cup
    X(ST0, { calm: 1, mouth: null, lean: 6, head: { tilt: 3 }, sphLeft: LEFT, fr: 8, settle: 1 })] };                                     // 6 round the cup: his own mind
  REL.s04_sam_set_down = 4;

  // ---- the visitor (standing; facing -1 toward Sam at the tea table). Angry throughout; the mouth never moves.
  const VIS = { turn: .32, root: [0, -.975], lean: 4, ptilt: 2, tilt: -1, tuck: .4, shrug: .3, head: { tilt: 10, dx: .04 }, expr: 'neutral', anger: 1,
    lB: lg(-.14, 0, -2), lF: lg(.12, 0, 3), aF: am(.02, .90, 'fist', -1, 4, 'front'), aB: am(-.04, .90, 'fist', -1, 4, 'back') };
  // carried low; clr: over the tea table it rides up clear of the cup (opts.aims.clear: the rim less 60 px; v2)
  const VH = (x2, h2) => X(VIS, X({ sph: X({ s: .30, push: -14, clr: 1, out: .25, F: { a: 62 }, B: { a: -40 } }, h2 || {}) }, x2));
  NEW.s04_vis_stand = { loop: true, follow: true, keys: [X(VIS, { fr: 8 }), X(VIS, { tst: 1.015, shrug: .34, fr: 8 })] };
  NEW.s04_vis_hold = { loop: true, follow: true, keys: [VH({ fr: 8 }), VH({ tst: 1.012, shrug: .34, fr: 8 }, { d: [0, -2] })] };
  // the walks (on 2s, POPP's walk legs): brisk, angry; carrying the sphere, or fists
  const WALK = POSES.walk.keys.map(k => { const q = copy(k); delete q.smear; return q; });
  NEW.s04_vis_walk_in = { loop: true, hold: 1, follow: true, keys: WALK.map((k, i) => X(k, {
    lean: 6, turn: .5, expr: 'neutral', anger: 1, shrug: .3, head: { tilt: 10 },
    sph: { s: .30, push: -14, clr: 1, out: .25, d: [0, (i % 4 === 1 ? 4 : i % 4 === 3 ? -3 : 0)], F: { a: 62 }, B: { a: -40 } } })) };
  NEW.s04_vis_walk = { loop: true, hold: 1, follow: true, keys: WALK.map(k => X(k, {
    lean: 7, expr: 'neutral', anger: 1, shrug: .3, head: { tilt: 10 }, aB: { s: 'fist' }, aF: { s: 'fist' } })) };
  // the hand-over: aims.give = the sphere's centre at the hand-over (page px; default STG: over the tea table, which is
  // Sam's contact point). On the belt the replay gives at the stack point: pass aims {give: <Sam's info.sphere2 at
  // drawing 0>}. Drawing 2 = CONTACT (Sam's drawing 2); RELEASE on 3.
  const GIVE_VIS = apOf(VIS_TEA, 1.5, -1, STG.tea.give);
  NEW.s04_vis_give = { loop: false, follow: true, hero: 2, keys: [
    VH({ fr: 2 }),                                                                                                                 // 0 holding it
    VH({ lean: 12, root: [.03, -.965], lF: lg(.22, 0, 2), head: { tilt: 14 }, tea: { lean: 6, head: { tilt: 16 } } },
      { at: 'give', ap: GIVE_VIS, mix: .5, F: { a: 90, inset: -20 }, B: { a: -90, inset: -30 } }),                                // 1 pushes it out (tea: over the cup, clear of it)
    VH({ lean: 18, root: [.06, -.955], lF: lg(.28, 0, 0), head: { tilt: 16 }, tea: { lean: 8, head: { tilt: 18 } } },
      { at: 'give', ap: GIVE_VIS, mix: 1, F: { a: 120, inset: -30 }, B: { a: -150, inset: -40 } }),                               // 2 CONTACT (Sam's hands on it)
    X(VIS, { lean: 14, root: [.05, -.96], lF: lg(.28, 0, 0), head: { tilt: 14 }, sphLeft: { at: 'give', ap: GIVE_VIS, hide: true },
      aF: am(.34, .62, 'open', -1, -10, 'front', { splay: 1.2 }), aB: am(.28, .58, 'open', -1, -20, 'back', { splay: 1.2 }), fr: 2,
      tea: { lean: 10, aF: { h: [.32, .22] }, aB: { h: [.26, .18] } } }),                                                         // 3 RELEASE: the hands come off (tea: above the steam)
    X(VIS, { lean: 6, root: [.02, -.97], lF: lg(.20, 0, 0), head: { tilt: 10 }, fr: 2 }),                                                           // 4 straightens, fists
    X(VIS, { lean: 4, head: { tilt: 10 }, fr: 6, settle: 1 })] };                                                                                    // 5 held: a hard look
  REL.s04_vis_give = 3;
  // turning away (2 drawings: a look back over the shoulder, then the back view) and the walk away (view 'back', into the
  // door in the back wall; the page shrinks the scale a little as they go)
  // v2 (the author's note): seen from behind, both arms hang at the sides, outside the coat; nothing crosses its back
  const BKW = { view: 'back', turn: 0, lean: 2, shrug: .28, tuck: .5, head: { tilt: 6 }, expr: 'neutral', anger: 1, aF: am(.08, .93, 'fist', -1, 4, 'front'), aB: am(-.08, .93, 'fist', 1, -4, 'front'),
    lB: lg(-.09, 0, 0), lF: lg(.09, 0, 0), root: [0, -.975] };
  NEW.s04_vis_turn = { loop: false, follow: true, hero: 1, keys: [
    X(VIS, { lean: 2, head: { tilt: 6, flip: 1 }, lB: lg(-.10, 0, -2), lF: lg(.06, -.04, 10), fr: 2 }),
    X(BKW, { fr: 4, settle: 1 })] };
  NEW.s04_vis_walk_away = { loop: true, follow: true, keys: [
    X(BKW, { root: [0, -.95], lB: lg(-.09, 0, 0), lF: lg(.09, -.07, -30), fr: 1 }),
    X(BKW, { root: [0, -.975], lB: lg(-.09, 0, 0), lF: lg(.08, -.02, -10), fr: 1 }),
    X(BKW, { root: [0, -.95], lB: lg(-.09, -.07, -30), lF: lg(.09, 0, 0), fr: 1 }),
    X(BKW, { root: [0, -.975], lB: lg(-.08, -.02, -10), lF: lg(.09, 0, 0), fr: 1 })] };
  // out through the door (back view, at the door): the near hand to its handle (aims.handle, page px; default STG
  // (872, 1040)), pulls it open toward them, steps through. The door and its front edge are Sets'.
  // v2: the reaching arm goes in FRONT of the body, so from behind it is tucked behind the coat (z 'back'), the elbow out
  // to the side: only the hand shows past the coat's edge as it pulls the door open
  const HDL = (s, x2) => Object.assign({ at: 'aim', ap: [80, -330], tag: 'handle', ao: [-.30, 0], ra: 0, s, b: 1, r: 0, z: 'back', hi: 'aim' }, x2);
  NEW.s04_vis_exit = { loop: false, follow: true, hero: 1, keys: [
    X(BKW, { aF: HDL('open', { ao: [-.45, .05] }), fr: 2 }),                                                                             // 0 reaches
    X(BKW, { aF: HDL('grip'), fr: 2 }),                                                                                                  // 1 grips the handle
    X(BKW, { lean: -3, root: [-.02, -.97], aF: HDL('grip', { td: [-70, 0] }), fr: 3 }),                                                  // 2 pulls it open (the hand comes back 70 px)
    X(BKW, { root: [.02, -.95], lF: lg(.10, -.08, -30), aF: am(.10, .80, 'fist', -1, 0, 'front'), fol: 0, fr: 2 }),                      // 3 steps through (v2: no follow-through: the lagging sleeves showed skin)
    X(BKW, { root: [.02, -.975], lB: lg(-.08, -.06, -20), aF: am(.06, .90, 'fist', -1, 0, 'front'), fr: 4, settle: 1 })] };             // 4 gone in

  // ---- research [1]: participants A and B, seated side-on (facing +1) before a screen at eye height (the faces). Hands
  // in the lap; with opts.table (a desk top) they rest on it. remember = holding the password in mind: the lips pressed,
  // a small frown of effort, the eyes on the screen, the near fingers tapping (on 2s). opts.anger takes the faces' mood.
  const PD0 = X(SB0, { lean: 6, tilt: 2, tuck: .5, head: { tilt: 0, dx: .03 }, expr: 'neutral', anger: 0, gaze: [.8, 0],
    aF: LAPF, aB: LAPB, desk: { aF: ON(-.10, -.03, 'relax', -6, 'front'), aB: ON(-.16, -.03, 'relax', -6, 'back') } });
  NEW.s04_p1_watch = { loop: true, follow: true, keys: [X(PD0, { fr: 10 }), X(PD0, { tst: 1.01, head: { tilt: 1 }, fr: 10 })] };
  const PR = (x2) => X(PD0, X({ lean: 9, head: { tilt: 2 }, mouth: 'press', gaze: [.8, .05] }, x2));
  NEW.s04_p1_remember = { loop: true, follow: true, keys: [
    PR({ aF: X(LAPF, { s: 'open', splay: .9, r: -22 }), desk: { aF: ON(-.08, -.05, 'open', -16, 'front', { splay: .9 }) }, fr: 2 }),
    PR({ fr: 2 }),
    PR({ head: { tilt: 3 }, aF: X(LAPF, { s: 'open', splay: .9, r: -22 }), desk: { aF: ON(-.08, -.05, 'open', -16, 'front', { splay: .9 }) }, fr: 2 }),
    PR({ head: { tilt: 3 }, fr: 6 })] };

  // ---- research [2]: the recall participant, seated (facing +1): recalling a memory (eyes up to the memory frame, above
  // and ahead; a fist to the chin), then dwelling (rumination: chin on the hand, head down, hunched, the other fist tight,
  // anger rising; a tense looping rock) or reframing (reappraisal: the hand comes down, leaned back, shoulders down, an
  // even look at it, a blink now and then; calmer, no smile). With opts.table (a desk top) the free hands rest on it.
  const DESK = { aF: ON(-.10, -.03, 'relax', -6, 'front'), aB: ON(-.16, -.03, 'relax', -6, 'back') };
  const P2S = X(SB0, { lean: 4, tilt: 2, tuck: .5, head: { tilt: 2, dx: .03 }, expr: 'neutral', anger: 0, aF: LAPF, aB: LAPB, desk: DESK });
  const CHIN = (x2) => Object.assign({ at: 'chin', ao: [-.10, .62], s: 'fist', b: -1, r: 0, z: 'front', ra: -70 }, x2);
  const NODF = { desk: { aF: null } };   // the near hand is busy (the chin): only the far one goes to the desk
  NEW.s04_p2_recall = { loop: false, follow: true, hero: 2, keys: [
    X(P2S, { gaze: [.8, 0], fr: 3 }),
    X(P2S, { head: { tilt: -6 }, gaze: [.6, -.8], fr: 2 }),                                                                     // the eyes go up
    X(P2S, X(NODF, { head: { tilt: -14, dx: .02 }, lean: 0, gaze: [.6, -.9], aF: CHIN(), fr: 8, settle: 1 }))] };               // a fist to the chin: remembering (held)
  const DW = (a, x2) => X(P2S, X(NODF, X({ turn: .38, shrug: .38, tuck: .3, lean: 18, bend: 8, head: { tilt: 20, dx: .05 }, anger: a,
    aF: CHIN({ ao: [-.16, .66], ra: -95 }), aB: { kn: 'F', ko: [-.5, -.45], s: 'fist', b: -1, r: -20, z: 'back' },
    desk: { aB: ON(-.18, -.03, 'fist', -6, 'back') } }, x2)));
  NEW.s04_p2_dwell = { loop: false, follow: true, hero: 3, keys: [
    X(P2S, X(NODF, { head: { tilt: -14, dx: .02 }, lean: 0, gaze: [.6, -.9], aF: CHIN(), fr: 2 })),
    DW(.6, { fr: 2 }),                                                                                                          // chin on the hand, head going down
    DW(.85, { lean: 22, bend: 10, head: { tilt: 24 }, fr: 2 }),
    DW(1, { lean: 17, head: { tilt: 19 }, fr: 2 }),                                                                             // the loop: a tense rock
    DW(1, { lean: 22, bend: 10, head: { tilt: 24 }, fr: 2 })] };
  LOOPF.s04_p2_dwell = 3;
  const RF = (x2) => X(P2S, X({ calm: 1, shrug: -.06, tuck: .7, desk: { aF: null, aB: null } }, x2));   // leaned back: the hands in the lap
  const RFH = { lean: -10, head: { tilt: -8 }, gaze: [.5, -.4] };                                                               // held: an even look
  NEW.s04_p2_reframe = { loop: false, follow: true, hero: 3, keys: [
    X(P2S, X(NODF, { head: { tilt: -14, dx: .02 }, lean: 0, gaze: [.6, -.9], aF: CHIN(), fr: 2 })),
    RF(X(NODF, { lean: -4, head: { tilt: -8 }, gaze: [.6, -.6], aF: CHIN({ ao: [-.06, .80] }), fr: 2 })),                       // the hand comes down, leaning back
    RF({ lean: -9, head: { tilt: -10 }, gaze: [.5, -.5], fr: 2 }),                                                              // back: taking it in (a wider view)
    RF(X(RFH, { fr: 10 })),
    RF(X(RFH, { blink: 1, fr: 1 })), RF(X(RFH, { blink: 2, fr: 1 })), RF(X(RFH, { blink: 1, fr: 1 })),                          // a blink
    RF(X(RFH, { tst: 1.008, fr: 8 }))] };
  LOOPF.s04_p2_reframe = 3;

  // ---- city passers-by (scale .45-.7; ground y 1420). The sphere (r 40 page) passes hand to hand along the street,
  // left to right: carry (walking with it), give (aims.give, page; default half a gap ahead), take (facing the giver, at
  // the same point), hold. While holding it they take its anger (anger .7); after giving it away it fades.
  const CK = { turn: .35, root: [0, -.965], lean: 3, ptilt: 2, tilt: -2, head: { tilt: 4 }, expr: 'neutral', anger: 0,
    lB: lg(-.17, 0, -3), lF: lg(.15, 0, 4), aB: am(-.06, .9, 'relax', -1, 4, 'back'), aF: am(.06, .88, 'relax', -1, 6, 'front') };
  const CKH = (x2, h2) => X(CK, X({ anger: .7, shrug: .2, sph: X({ s: .44, push: -6, F: { a: 60 }, B: { a: -36 } }, h2 || {}) }, x2));
  const CITY_GIVE = [STG.city.gap / 2 / STG.city.near, -330];
  NEW.s04_city_walk = { loop: true, hold: 1, follow: true, keys: WALK.map(k => X(k, { expr: 'neutral' })) };
  NEW.s04_city_carry = { loop: true, hold: 1, follow: true, keys: WALK.map((k, i) => X(k, {
    turn: .5, lean: 5, expr: 'neutral', anger: .7, shrug: .2, sph: { s: .44, push: -6, d: [0, (i % 4 === 1 ? 3 : i % 4 === 3 ? -2 : 0)], F: { a: 60 }, B: { a: -36 } } })) };
  NEW.s04_city_hold = { loop: true, follow: true, keys: [CKH({ fr: 8 }), CKH({ tst: 1.012, fr: 8 }, { d: [0, -2] })] };
  // give: the sphere held out to the next one (aims.give; default half a near gap ahead); the hand-over COPIES it (the
  // director's street): from drawing 3 the taker has their own, and the giver draws theirs back in, still angry
  NEW.s04_city_give = { loop: false, follow: true, hero: 2, keys: [
    CKH({ fr: 2 }),
    CKH({ lean: 10, lF: lg(.24, 0, 2) }, { at: 'give', ap: CITY_GIVE, mix: .5 }),
    CKH({ lean: 14, root: [.05, -.955], lF: lg(.28, 0, 0) }, { at: 'give', ap: CITY_GIVE, mix: 1, F: { a: 125, inset: -22 }, B: { a: -140, inset: -22 } }),   // CONTACT (take 1)
    CKH({ lean: 8, root: [.03, -.96], lF: lg(.22, 0, 1) }, { at: 'give', ap: CITY_GIVE, mix: .35 }),                                  // COPY: theirs now; this one comes back
    CKH({ lean: 4, fr: 6, settle: 1 })] };
  REL.s04_city_give = 3;
  NEW.s04_city_take = { loop: false, follow: true, hero: 3, keys: [
    X(CK, { lean: 4, aF: am(.36, .30, 'open', -1, -40, 'front', { splay: 1.2 }), aB: am(.28, .34, 'open', -1, -50, 'back', { splay: 1.2 }), fr: 2 }),
    CKH({ anger: .2, lean: 8 }, { at: 'give', ap: CITY_GIVE, mix: 1, F: { a: 155, inset: -22, s: 'open' }, B: { a: -165, inset: -20, s: 'open' } }),     // CONTACT
    CKH({ anger: .45, lean: 12, sq: [1.03, .95], root: [0, -.93], ones: 2 }, { d: [0, 10], sq: [1.04, .96] }),                  // the weight (1s)
    CKH({ anger: .6, lean: 6, ones: 2 }, { d: [0, 3] }),
    CKH({ fr: 6, settle: 1 })] };

  // ---- bake each sphere key's default hands into the key (so plain POPP.figure draws the default hold too)
  const defaultEnv = (ch, k) => k.seat ? { seatH: ch.leg * .48 + ch.ankle - ch.legW.thigh * .5 } : {};
  const BAKE_CH = name => name.startsWith('s04_sam') ? POPP.cast.sam : name.startsWith('s04_vis') ? CAST.visitor : name.startsWith('s04_city') ? CAST.city_a : CAST.p1;
  for (const n in NEW) for (const k of NEW[n].keys) if (k.sph) {
    const ch = BAKE_CH(n), h = sphereHold(ch, k, defaultEnv(ch, k), k.sph, {}, [0, 0], 1, 1);
    for (const sd of ['F', 'B']) if (h[sd]) k['a' + sd] = h[sd];
  }

  // ---- register (never replacing an existing pose)
  guard({ CAST, C, NEW, BACK_TOP }, 'short04');
  const names = [];
  for (const n of Object.keys(NEW)) {
    if (Object.prototype.hasOwnProperty.call(POSES, n)) { if (W.console) W.console.warn('short04 people.js: ' + n + ' exists; not replaced'); continue; }
    POSES[n] = NEW[n]; names.push(n);
  }

  // ================================================================== timing: on 2s, ones-aware, loopFrom
  function exposure(def) { return def.keys.map(k => k.ones ? (k.ones === true ? 1 : k.ones) : (k.fr || def.hold || 1) * 2); }
  function drawingAt(pose, t) {
    const def = POSES[pose]; if (!def) return null;
    const ex = exposure(def), tot = ex.reduce((a, b) => a + b, 0), lf = LOOPF[pose];
    let f = Math.floor(t * 24 + 1e-6), done = false;
    if (def.loop === false && lf != null) {
      const head = ex.slice(0, lf).reduce((a, b) => a + b, 0), tail = tot - head;
      if (f >= head) f = head + ((f - head) % tail);
    } else if (def.loop === false) { if (f >= tot - 1) done = true; f = clamp(f, 0, tot - 1); }
    else f = ((f % tot) + tot) % tot;
    f = Math.max(0, f);
    let i = 0; while (i < ex.length - 1 && f >= ex[i]) { f -= ex[i]; i++; }
    return { drawing: i, done, frame: f, frames: ex[i] };
  }
  const durationOf = pose => { const def = POSES[pose]; return def ? exposure(def).reduce((a, b) => a + b, 0) / 24 : 0; };
  const keyOf = (pose, o) => {
    const def = POSES[pose]; if (!def) return { key: {}, i: 0, def: null };
    const n = def.keys.length;
    const i = o.drawing != null ? ((o.drawing % n) + n) % n : o.t != null ? drawingAt(pose, o.t).drawing : (def.hero || 0);
    return { key: def.keys[i], i, def };
  };

  // ================================================================== head frames, the face overlay
  // page(u, v) = O + u U + v V, u and v in head heights in the head's own frame (+u = the way it faces, +v down)
  function frameProfile(info) {
    const P0 = info.head, d1 = sub(info.face, P0), d2 = sub(info.mouth, P0), det = .3 * .87 - .55 * .32;
    const U = [(.87 * d1[0] - .55 * d2[0]) / det, (.87 * d1[1] - .55 * d2[1]) / det];
    const V = [(.3 * d2[0] - .32 * d1[0]) / det, (.3 * d2[1] - .32 * d1[1]) / det];
    return { O: add(P0, mul(V, 1.05)), U, V };
  }
  function frameFlip(F, tiltDeg, fx) {
    const a = -2 * (tiltDeg || 0) * D2R, c = Math.cos(a), s = Math.sin(a);
    const U0 = add(mul(F.U, c), mul(F.V, s)), V0 = add(mul(F.U, -s), mul(F.V, c));
    return { O: add(F.O, mul(U0, -(fx || 0))), U: mul(U0, -1), V: V0 };
  }
  const at = (F, u, v) => [F.O[0] + u * F.U[0] + v * F.V[0], F.O[1] + u * F.U[1] + v * F.V[1]];
  const setFrame = (g, F) => g.setTransform(F.U[0], F.U[1], F.V[0], F.V[1], F.O[0], F.O[1]);
  const unit = F => Math.hypot(F.U[0], F.U[1]);
  function headFrame(info, k) { const hd = k.head || {}; let F = frameProfile(info); if (hd.flip) F = frameFlip(F, hd.tilt, hd.fx); return F; }
  // The anger face (from anger .2): the rig's neutral eye and brow, and over them a lid that slopes down to the nose (a
  // glare), the brow's inner half pulled down and in, and a set mouth (the rig's mouth hidden: no sneer, no teeth, no
  // shout); all of it scales with anger. calm: level brows, a flat mouth.
  // mouth 'soft' (a small closed line, the tea), 'press' (pressed lips, effort), 'flat'. flush: a terracotta wash on
  // the cheek (0-1). gaze [dx, dy]: the eye dot moved (-1..1; +x the way the head looks). blink 1 (half) | 2 (shut).
  const angerExpr = a => a >= .55 ? 'disgust' : a >= .2 ? 'fussy' : null;
  function faceOverlay(g, info, ch, o, k, st) {
    const hd = k.head || {};
    if ((hd.front || 0) > .01 || o.view === 'back' || k.view === 'back' || o.look) return null;
    if (!info.head || !info.face || !info.mouth) return null;
    const F = headFrame(info, k), h1 = unit(F), lw = (o.lw || LW) / h1, f = ch.face || {};
    const ink = o.outline ? (typeof o.outline === 'string' ? o.outline : C.line) : C.ink;
    const M0 = g.getTransform();
    g.save(); setFrame(g, F); g.lineCap = 'round'; g.lineJoin = 'round';
    const line = (pts, w) => { g.strokeStyle = ink; g.lineWidth = lw * w; g.beginPath(); g.moveTo(pts[0][0], pts[0][1]);
      if (pts.length === 3) g.quadraticCurveTo(pts[1][0], pts[1][1], pts[2][0], pts[2][1]); else for (let i = 1; i < pts.length; i++) g.lineTo(pts[i][0], pts[i][1]); g.stroke(); };
    const eyY = f.eyeY || -.56;
    if (!o.outline) {
      if (st.flush > 0) { g.fillStyle = `rgba(196,85,61,${(.5 * st.flush).toFixed(3)})`; g.beginPath(); g.ellipse(.15, -.37, .14, .08, -.12, 0, TAU); g.fill(); }
      // gaze / blink: the eye repainted (skin, then the moved dot or the lid)
      if ((st.gaze || st.blink) && !st.ax) {
        g.fillStyle = ch.skin; g.beginPath(); g.arc(.22, eyY, .075, 0, TAU); g.fill();
        if (st.blink === 2) line([[.15, eyY + .01], [.22, eyY + .03], [.29, eyY + .005]], 1.1);
        else {
          const gz = st.gaze || [0, 0], ex = .22 + gz[0] * .045, ey = eyY + gz[1] * .04;
          g.fillStyle = C.ink; g.beginPath(); g.arc(ex, ey + (st.blink === 1 ? .015 : 0), .054, 0, TAU); g.fill();
          if (st.blink === 1) { g.fillStyle = ch.skin; g.fillRect(.13, ey - .09, .18, .085); line([[.14, ey - .005], [.30, ey - .005]], 1.1); }
        }
      }
    }
    if (st.ax) {
      // the rig draws its neutral dot eye and arched brow; anger = a lid sloping down to the nose over the dot (painted in
      // skin: no extra ink, so it stays an eye at phone size, not a bar) and the brow's inner half pulled down toward it
      const A = st.anger;
      if (!o.outline) {
        const lo = eyY - .062, li = eyY - .062 + .08 * A;
        g.fillStyle = ch.skin; g.beginPath(); g.moveTo(.15, lo); g.lineTo(.35, li); g.lineTo(.35, -.712); g.lineTo(.27, -.712); g.lineTo(.15, eyY - .12); g.closePath(); g.fill();
      }
      if (f.brow) line([[.18, -.738], [.26, -.728 + .02 * A], [.345, -.705 + .06 * A]], 1.35 + .2 * A);
      line([[.205, -.152], [.225, -.174], [.35, -.18]], 1.3);                                          // the set mouth
    } else if (st.mouth === 'press') {
      if (f.brow) line([[.12, -.69], [.21, -.715], [.32, -.69]], 1.4);
      line([[.22, -.17], [.285, -.176], [.35, -.172]], 1.5);
    } else if (st.mouth === 'soft') line([[.24, -.172], [.30, -.178], [.35, -.172]], 1.1);
    else if (st.calm || st.mouth === 'flat') line([[.22, -.174], [.35, -.18]], 1.15);
    g.setTransform(M0); g.restore();
    return F;
  }
  // eyes for info (device px): the near eye (the dot) and the far one hidden behind the nose
  function eyesOf(F, ch) {
    const eyY = (ch.face || {}).eyeY || -.56, h1 = unit(F);
    const mk = (u, hidden) => { const c = at(F, u, eyY); return { x: c[0], y: c[1], r: .055 * h1, hidden: !!hidden }; };
    return [mk(.22), mk(.40, true)].sort((a, b) => a.x - b.x);
  }

  // ================================================================== the stimulus faces (research [1]): front, simple
  // face(g, x, y, r, mood, o): centred on (x, y), r = the face's half-height (page px; 80 -> 138 x 160; a value under 5
  // is read as a scale s, r = 80 s). mood -1 (angry) .. 0 .. +1 (happy), or an object {mood, who, lw} in its place; o =
  // {who, lw}. who 0-5 picks the person. Flat: hair, ears, a skin disc, dot eyes, brows, a nose hook, a mouth. Anger takes
  // the sphere's colour (a terracotta wash).
  const FACES = [
    { skin: '#c98b62', hair: '#2a1d16', cap: 'side' }, { skin: '#f0c4a0', hair: '#8a3d26', cap: 'bob' }, { skin: '#6e4430', hair: '#1a1310', cap: 'crop' },
    { skin: '#e2ad86', hair: '#cfc6b6', cap: 'crop' }, { skin: '#9a6142', hair: '#1d1613', cap: 'long' }, { skin: '#d9a27a', hair: '#4a3328', cap: 'side' }];
  function mixHex(a, b, t) {
    const pa = parseInt(a.slice(1), 16), pb = parseInt(b.slice(1), 16), ch = (n, s) => (n >> s) & 255;
    const m = s => Math.round(lerp(ch(pa, s), ch(pb, s), t));
    return '#' + ((1 << 24) | (m(16) << 16) | (m(8) << 8) | m(0)).toString(16).slice(1);
  }
  function face(g, x, y, r, m0, o1) {
    const o = Object.assign({}, typeof m0 === 'number' ? { mood: m0 } : (m0 || {}), o1 || {});
    if (typeof m0 === 'number') o.mood = m0;
    const s = r == null ? 1 : r < 5 ? r : r / 80;
    const m = clamp(o.mood || 0, -1, 1), A = Math.max(0, -m), Hp = Math.max(0, m), id = FACES[(((o.who || 0) % FACES.length) + FACES.length) % FACES.length];
    const R = 80 * s, lw = o.lw || LW;
    g.save(); g.translate(x, y); g.lineCap = 'round'; g.lineJoin = 'round';
    const ink = C.ink, skinA = A > 0 ? mixHex(id.skin, C.terracotta, .32 * A) : id.skin;
    if (id.cap === 'long' || id.cap === 'bob') { g.fillStyle = id.hair; g.beginPath(); g.ellipse(0, R * (id.cap === 'long' ? .2 : .02), R * 1.06, R * (id.cap === 'long' ? 1.14 : .98), 0, 0, TAU); g.fill(); }
    g.fillStyle = id.skin; for (const sx of [-1, 1]) { g.beginPath(); g.ellipse(sx * R * .88, R * .06, R * .15, R * .2, 0, 0, TAU); g.fill(); }
    g.beginPath(); g.ellipse(0, 0, R * .86, R, 0, 0, TAU); g.fill();
    // anger takes the sphere's colour: a terracotta wash rising with it (muted)
    if (A > 0) { g.fillStyle = skinA; g.beginPath(); g.ellipse(0, R * .16, R * .72, R * .52, 0, 0, TAU); g.fill(); }
    g.fillStyle = id.hair; g.beginPath();
    if (id.cap === 'crop') { g.ellipse(0, -R * .58, R * .84, R * .46, 0, Math.PI, TAU); g.closePath(); }
    else { g.moveTo(-R * .9, -R * .1); g.bezierCurveTo(-R * .98, -R * 1.04, R * .98, -R * 1.12, R * .9, -R * .1);
      g.bezierCurveTo(R * .72, -R * .56, R * .2, -R * .64, id.cap === 'side' ? -R * .22 : 0, -R * .5);
      g.bezierCurveTo(-R * .5, -R * .6, -R * .8, -R * .42, -R * .9, -R * .1); g.closePath(); }
    g.fill();
    const ey = -R * .06, ex = R * .33, er = R * .085;
    for (const sx of [-1, 1]) {
      if (Hp > .7) { g.strokeStyle = ink; g.lineWidth = lw * 1.4; g.beginPath(); g.arc(sx * ex, ey + er * .8, er * 1.15, Math.PI * 1.15, Math.PI * 1.85); g.stroke(); }
      else {
        g.fillStyle = ink; g.beginPath(); g.arc(sx * ex, ey, er, 0, TAU); g.fill();
        if (A > .3) {   // the lid comes down from the inner corner: a glare
          g.fillStyle = id.skin; g.beginPath();
          g.moveTo(sx * (ex - er * 1.6), ey - er * 1.7); g.lineTo(sx * (ex + er * 1.6), ey - er * 1.7);
          g.lineTo(sx * (ex + er * 1.6), ey - er * .5 * (A - .3)); g.lineTo(sx * (ex - er * 1.6), ey + er * .55 * (A - .3) * 1.6); g.closePath(); g.fill();
        }
      }
    }
    g.strokeStyle = ink; g.lineWidth = lw * (1.7 + 1.1 * A);
    for (const sx of [-1, 1]) {
      const yo = ey - R * (.25 + .07 * Hp), inY = yo + R * .17 * A - R * .02 * Hp, outY = yo - R * .06 * A - R * .02 * Hp;
      g.beginPath(); g.moveTo(sx * R * .12, inY); g.quadraticCurveTo(sx * R * .32, Math.min(inY, outY) - R * .05 * (1 - A), sx * R * .52, outY); g.stroke();
    }
    g.lineWidth = lw * 1.1; g.beginPath(); g.moveTo(-R * .01, R * .08); g.quadraticCurveTo(R * .08, R * .22, -R * .05, R * .26); g.stroke();
    const my = R * .52, mw = R * (.26 + .1 * Hp - .04 * A), cornerY = my - R * .12 * Hp + R * .07 * A, mid = my + R * .14 * Hp - R * .10 * A;
    if (Hp > .7) { g.fillStyle = '#5b1020'; g.beginPath(); g.moveTo(-mw, cornerY); g.quadraticCurveTo(0, mid + R * .2, mw, cornerY); g.closePath(); g.fill(); g.lineWidth = lw * 1.2; g.stroke(); }
    else { g.lineWidth = lw * 1.4; g.beginPath(); g.moveTo(-mw, cornerY); g.quadraticCurveTo(0, mid + (mid - cornerY), mw, cornerY); g.stroke(); }
    g.restore();
    return { x, y, r: R };
  }

  // ================================================================== the wrapper
  // a point in the call's coordinates -> POPP table space (Short 03's)
  function tableSpace(ch, o, scale, facing, q) {
    const tb = o.table, st = o.seat;
    if (!isObj(tb) || !ch.arm || !ch.leg) return null;
    const top = tb.top != null ? tb.top : tb.h != null && o.y != null ? o.y - tb.h : null;
    const ox = o.x != null ? o.x : isObj(st) && st.x != null ? st.x + .06 * ch.leg * scale * facing : null;
    if (top == null || ox == null) return null;
    const tX = tb.dx != null ? tb.dx / scale : tb.back != null ? ch.leg * .04 : ch.leg * .3;
    const kD = tb.depth != null ? tb.depth : o.depth != null ? o.depth : tb.back != null ? .5 : 1;
    const A = ch.arm * (q && q.st ? 1 + q.st : 1);
    const f = p => [((p[0] - ox) * facing / scale - tX) / (A * kD), (p[1] - top) / (A * scale)];
    f.unit = A * kD;
    return f;
  }
  function standInSphere(g, a) {   // until Sets' sphere lands: a flat terracotta disc, a soft shade, an ink rim
    const sq = a.squash || [1, 1], r = a.r;
    g.save(); g.translate(a.x, a.y + r * (1 - sq[1])); g.scale(sq[0], sq[1]);
    if (a.outline) { g.strokeStyle = typeof a.outline === 'string' ? a.outline : C.line; g.lineWidth = (a.lw || LW) / sq[0]; g.beginPath(); g.arc(0, 0, r, 0, TAU); g.stroke(); g.restore(); return; }
    g.fillStyle = C.terracotta; g.beginPath(); g.arc(0, 0, r, 0, TAU); g.fill();
    g.save(); g.beginPath(); g.arc(0, 0, r, 0, TAU); g.clip();
    g.fillStyle = 'rgba(22,18,26,0.16)'; g.beginPath(); g.arc(-r * .22, -r * .2, r * 1.02, 0, TAU); g.rect(-r * 2, -r * 2, r * 4, r * 4); g.fill('evenodd'); g.restore();
    g.strokeStyle = C.ink; g.lineWidth = (a.lw || LW) / Math.min(sq[0], sq[1]); g.beginPath(); g.arc(0, 0, r, 0, TAU); g.stroke();
    g.restore();
  }
  function drawSphere(g, fn, a) {
    const f = typeof fn === 'function' ? fn : (W.POPW && W.POPW.short04 && typeof W.POPW.short04.sphere === 'function')
      ? (gg, b) => W.POPW.short04.sphere(gg, b.x, b.y, b.r, { squash: b.squash, outline: b.outline, lw: b.lw }) : standInSphere;
    g.save(); f(g, a); g.restore();
  }
  // passes: 'back' (behind the body), 'body' (+ the face overlay), 'farArm' (the far arm when it goes behind the sphere),
  // 'sphere', 'nearArm' (the near arm, and the far arm too when it is not on the sphere), 'arms' (both arms, no sphere);
  // or POPP's 'front' / 'table'. Default: all of them in that order (o.under is drawn after 'body').
  function figure(g, who, o) {
    o = Object.assign({}, o || {});
    let ch = castOf(who); if (!ch) throw new Error('short04: unknown character ' + who);
    const pose = o.pose || 'stand';
    const K = keyOf(pose, o);
    let k = o.mod ? merge(K.key || {}, o.mod) : (K.key || {});
    // v2: a key's tea {...} is how it plays at the tea table (aims.clear set: the cup to keep clear of); elsewhere (the
    // belt's replays) the key as it was. It reaches POPP through the mod, like the hands
    const teaMod = isObj(k.tea) && keepOuts(o, 1).length ? k.tea : null;
    if (teaMod) k = merge(k, teaMod);
    if ((o.view || k.view) === 'back' && BACK_TOP[ch.id]) ch = Object.assign({}, ch, { top: BACK_TOP[ch.id] });
    const scale = o.scale == null ? 1 : o.scale;
    const facing = o.facing != null ? (o.facing < 0 ? -1 : 1) : isObj(o.seat) && o.seat.facing ? (o.seat.facing < 0 ? -1 : 1) : 1;
    o.facing = facing;
    if (o.lw == null) o.lw = ch.lw || LW;
    if (o.t != null && o.drawing == null) o.drawing = K.i;   // our timing (loopFrom), POPP draws that drawing
    if (o.anchor === 'waist' && K.def && !K.def.keys[0].seat) {
      const m = waistMark(ch, [o.x || 0, o.y || 0], K.def.keys[0].root || [0, -.97], scale, facing); o.x = m[0]; o.y = m[1];
    }
    let mark = [o.x || 0, o.y || 0], env = {};
    if (k.seat) { const se = seatEnv(ch, o, scale, facing); env = se.env; mark = [se.ox, se.oy]; }
    const mod = teaMod ? copy(teaMod) : {};
    for (const sd of ['F', 'B']) if (mod['a' + sd]) mod['a' + sd] = k['a' + sd];
    const setArm = (sd, nu) => { mod['a' + sd] = replaceArm(k['a' + sd], nu); };
    // desk hands when there is a desk
    if (k.desk && o.table) for (const sd of ['F', 'B']) if (k.desk['a' + sd]) setArm(sd, k.desk['a' + sd]);
    // stepping down: drop {B, F, R} x the vector from the mark to opts.to (page px; default the belt's drop, straight down)
    if (k.drop) {
      const to = P2(o.to), T = to ? [(to[0] - mark[0]) * facing / scale / ch.leg, (to[1] - mark[1]) / scale / ch.leg]
        : [0, (o.belt != null ? o.belt : (STG.belt.floor.y - STG.belt.top)) / scale / ch.leg];
      const d = k.drop;
      for (const sd of ['B', 'F']) { const q = k['l' + sd]; if (q && d[sd]) mod['l' + sd] = { f: add(q.f, mul(T, d[sd])) }; }
      if (d.R) { const rn = k.root || [0, -.97]; mod.root = add(rn, mul(T, d.R)); }
    }
    // the face
    const anger = clamp(o.anger != null ? o.anger : k.anger != null ? k.anger : (ch.anger || 0), 0, 1);
    const ax = angerExpr(anger);
    const st = { ax, anger, calm: o.calm != null ? o.calm : k.calm, mouth: o.mouth !== undefined ? o.mouth : k.mouth,
      gaze: o.gaze !== undefined ? o.gaze : k.gaze, blink: o.blink != null ? o.blink : k.blink,
      flush: clamp(o.flush != null ? o.flush : ch.flush || 0, 0, 1) };
    if (ax && !o.expr) o.expr = 'neutral';
    else if (st.calm && !o.expr && (!k.expr || k.expr === 'neutral')) o.expr = 'calm';
    const ownMouth = !!(ax || (st.mouth && st.mouth !== 'none') || (st.calm && !ax));
    let kk = Object.keys(mod).length ? merge(k, mod) : k;
    // the sphere (and the second one)
    let hold = null;
    if (kk.sph) {
      hold = sphereHold(ch, kk, env, kk.sph, o, mark, scale, facing);
      for (const sd of ['F', 'B']) if (hold[sd] && !o['aim' + sd]) setArm(sd, hold[sd]);
    }
    let s2 = null;
    if (kk.sph2 && hold) {
      const q = kk.sph2, r = q.R ? radiusOf(o, q.R, scale) : hold.r;
      let c2 = add(hold.c, mul(q.p, r));
      const pg = tagPt(o, q.at), hp = q.hp != null ? tagPt(o, 'heap') : null;
      if (pg) c2 = lerp2(c2, apOf(mark, scale, facing, pg), q.mix == null ? 1 : q.mix);
      if (hp) {   // to the heap instead: from ON TOP along an arc
        const top = add(hold.c, mul([.30, -1.98], r)), h = apOf(mark, scale, facing, hp);
        c2 = add(lerp2(top, h, q.hp), [0, -1.4 * r * Math.sin(Math.PI * q.hp)]);
      }
      s2 = { c: c2, r, sq: q.sq || null, z: q.z || 'front' };
    }
    let left = null;
    if (kk.sphLeft) {
      const q = kk.sphLeft, r = radiusOf(o, q.R, scale), pg = sphereTarget(o, q, r * scale);
      const c = pg ? apOf(mark, scale, facing, pg) : q.ap; if (c) left = { c, r, sq: null, hide: !!q.hide };
      // letting go: the hands just off it, placed on the sphere where it was left (so they fit any radius)
      if (c && kk.letgo) { const h = elbows(handsOn(c, r, kk.letgo), kk.letgo, ch, kk, env, o, mark, scale, facing); for (const sd of ['F', 'B']) if (h[sd] && !o['aim' + sd]) setArm(sd, h[sd]); }
    }
    // tagged aims -> POPP's aimF / aimB (page px); a key's td offsets it (page px)
    for (const sd of ['F', 'B']) {
      const q = (mod['a' + sd] || kk['a' + sd]); if (!q || !q.tag || o['aim' + sd]) continue;
      const p = tagPt(o, q.tag);
      if (p) o['aim' + sd] = q.td ? add(p, q.td) : p;
      else if (q.td && q.at === 'aim' && q.ap) mod['a' + sd] = merge(mod['a' + sd] || {}, { ap: add(q.ap, [q.td[0] / scale * facing, q.td[1] / scale]) });
    }
    // opts.aimF / aimB move a table-space (tb) hand (Short 03's rule: the hand's centre lands on it)
    for (const sd of ['F', 'B']) {
      const q = mod['a' + sd] || kk['a' + sd], a0 = o['aim' + sd];
      if (!a0 || !q || !q.tb || q.at === 'aim') continue;
      const T = tableSpace(ch, o, scale, facing, q);
      let m = { at: 'aim', tb: null, tk: null, fl: 0, ao: [-.6, 0], hi: 'aim' };
      if (T) { const v = T(P2(a0)), x = v[0] - .6 * ch.hand / T.unit; m = { tb: [x, v[1]], tk: [x - FORE(x), v[1] + .03], fl: 0 }; }
      mod['a' + sd] = merge(mod['a' + sd] || {}, m);
    }
    kk = Object.keys(mod).length ? merge(k, mod) : k;
    // a cup in hand: the page's cup (opts.cup(g, a)) replaces POPP's teacup, at the same place
    const held = { F: o.holdF !== undefined ? o.holdF : kk.holdF, B: o.holdB !== undefined ? o.holdB : kk.holdB };
    const cupHeld = held.F === 'teacup';
    let cupArg = null, pass = 'all';
    const nearPass = () => pass === 'all' || pass === 'nearArm' || pass === 'arms' || pass === 'front';
    // (no opts.cup: Sets' POPW.short04.cupInHand when kit/world.js is loaded; cup: false keeps POPP's teacup)
    const cupFn = typeof o.cup === 'function' ? o.cup : o.cup !== false && W.POPW && W.POPW.short04 && typeof W.POPW.short04.cupInHand === 'function'
      ? (gg, a) => W.POPW.short04.cupInHand(gg, a) : null;
    if (cupFn && cupHeld) {
      held.F = (gg, a) => {
        const u = [Math.cos(a.angle), Math.sin(a.angle)], c = add(a.fist, mul(u, .66 * a.H));
        cupArg = { x: c[0], y: c[1], tilt: ((kk.aF || {}).cupTilt || 0) * facing, s: a.H / 72, handle: a.fist, slosh: (kk.aF || {}).slosh || 0, facing };
        if (nearPass()) cupFn(gg, cupArg); return c;
      };
    }
    // a page holdF function draws only on the near-arm pass
    for (const sd of ['F', 'B']) { const h = held[sd]; if (typeof h === 'function') held[sd] = (gg, a) => { if (nearPass()) return h(gg, a); gg.save(); gg.globalAlpha = 0; const r = h(gg, a); gg.restore(); return r; }; }
    const base = Object.assign({}, o, { mod: merge(o.mod || {}, mod), holdF: held.F, holdB: held.B });
    for (const f of ['sphere', 'under', 'cup', 'aims', 'anger', 'calm', 'flush', 'gaze', 'belt', 'to', 'sphereR', 'lapR', 'radii', 'mouth', 'blink', 'anchor', 'outline', 'outlineFill', 'sphereOutline', 'layer', 'n', 'side', 'far', 'who']) delete base[f];
    if (o.outline) Object.assign(base, { absent: true, absentColor: typeof o.outline === 'string' ? o.outline : C.line }, o.outlineFill ? { absentFill: o.outlineFill } : {});
    const hideMouth = ownMouth && !o.outline;
    const callP = (layer, absent) => {
      const ab = [].concat(absent || [], hideMouth ? ['mouth'] : []);
      const op = Object.assign({}, base, layer ? { layer } : {});
      if (ab.length && !o.outline) Object.assign(op, { absent: ab, absentColor: 'rgba(0,0,0,0)' });
      return POPP.figure(g, ch, op);
    };
    const toPage = v => [mark[0] + v[0] * scale * facing, mark[1] + v[1] * scale];
    const M0 = g.getTransform(), kDev = Math.sqrt(Math.abs(M0.a * M0.d - M0.b * M0.c));
    const toDev = v => { const q = M0.transformPoint(new DOMPoint(mark[0] + v[0] * scale * facing, mark[1] + v[1] * scale)); return [q.x, q.y]; };
    const sArg = (s, which) => ({ x: toPage(s.c)[0], y: toPage(s.c)[1], r: s.r * scale, squash: s.sq, lw: o.lw, facing, which, outline: o.sphereOutline != null ? o.sphereOutline : (o.outline || false) });
    const wantSph = !!o.sphere;
    const sphOne = hold || left;
    const farOn = !!(hold && hold.B) && !o.outline;   // the far hand is on the sphere: its arm goes behind it
    const infoOnly = () => { pass = 'none'; return POPP.figure(g, ch, Object.assign({}, base, { layer: 'back', absent: true, absentColor: 'rgba(0,0,0,0)', absentFill: null })); };
    const want = o.layer || 'all';
    let info = null, F = null;
    const doBack = () => { pass = 'back'; if (wantSph && s2 && s2.z === 'back') drawSphere(g, o.sphere, sArg(s2, 2)); return callP('back'); };
    const doBody = () => { pass = 'body'; const i = callP('body'); F = faceOverlay(g, i, ch, o, kk, st); return i; };
    const doFar = () => { pass = 'farArm'; return farOn ? callP('arms', ['armF', 'handF', 'prop']) : null; };
    const doSph = () => { if (!wantSph) return; if (sphOne && !sphOne.hide) drawSphere(g, o.sphere, sArg(sphOne, 1)); if (s2 && s2.z !== 'back') drawSphere(g, o.sphere, sArg(s2, 2)); };
    const doNear = () => { pass = 'nearArm'; return callP('arms', farOn ? ['armB', 'handB'] : []); };
    const simple = !wantSph && !o.under && !hideMouth && !st.flush && !st.gaze && !st.blink && !o.outline && want === 'all';
    if (simple) { info = POPP.figure(g, ch, base); }
    else if (want === 'all') {
      doBack(); info = doBody();
      if (o.under) { g.save(); o.under(g); g.restore(); }
      doFar(); doSph();
      const a = doNear(); for (const f of ['handF', 'handB', 'propF', 'propB', 'cupRim']) if (a[f]) info[f] = a[f];
    } else if (want === 'back') info = doBack();
    else if (want === 'body') info = doBody();
    else if (want === 'farArm') { info = doFar() || infoOnly(); }
    else if (want === 'sphere') { doSph(); info = infoOnly(); }
    else if (want === 'nearArm') info = doNear();
    else if (want === 'arms') { pass = 'arms'; info = callP('arms'); }
    else { pass = want; info = callP(want); if (want === 'front') F = faceOverlay(g, info, ch, o, kk, st); }
    info = Object.assign({}, info);
    if (!F && info.head && info.face && info.mouth && o.view !== 'back' && kk.view !== 'back') F = headFrame(info, kk);
    if (F) { info.eyes = eyesOf(F, ch); info.eyeL = info.eyes[0]; info.eyeR = info.eyes[1]; }
    info.pose = pose; info.release = REL[pose] != null && info.drawing === REL[pose];
    info.anger = anger; info.flush = st.flush;
    info.cupHeld = cupHeld;
    if (cupArg) info.cup = cupArg;
    const one = hold || left;
    if (one) {
      const c = toDev(one.c);
      info.sphere = { x: c[0], y: c[1], r: one.r * scale * kDev, squash: one.sq || null, held: !!hold };
      if (hold) {
        const an = { chest: toDev(sub(one.c, [one.r, 0])) };
        for (const sd of ['F', 'B']) if (hold['p' + sd]) an['hand' + sd] = toDev(hold['p' + sd]);
        if (kk.sph.F) { const a2 = (kk.sph.F.a + 34) * D2R; an.armF = toDev(add(one.c, mul([Math.cos(a2), Math.sin(a2)], one.r))); }
        info.anchors = an;
      }
    }
    if (s2) { const c = toDev(s2.c); info.sphere2 = { x: c[0], y: c[1], r: s2.r * scale * kDev, squash: s2.sq, z: s2.z }; }
    return info;
  }

  // ================================================================== hooks (role defaults from the director's marks)
  const T1 = STG.tea, B1 = STG.belt, R1 = STG.research1, R2 = STG.research2, CY = STG.city;
  const withAims = (o, d) => Object.assign({}, o || {}, { aims: Object.assign({}, d, (o || {}).aims) });
  const seatAt = (seat, feet, scale) => ({ x: seat.x, y: seat.y, floor: seat.y + feet * scale });
  const hooks = {
    // Sam at the tea table: seat top (250, 1345), floor 1560, scale 1.5, table top 1190; the sphere r 136 in his lap at
    // (405, 1182); radii give 160 (the visitor's, at the hand-over (610, 864)); set down at aims.rest (822, 1050)
    // v2: the set-down draws opts.sphereR throughout (no radii.rest) and lands it on the table top; aims.lap is the
    // centre as given (opts.lapR: the radius it was marked for, so another sphereR moves with the hold); aims.clear /
    // aims.steam = the cup's keep-outs
    samTea: (g, o) => figure(g, 'sam', Object.assign({ pose: 's04_sam_tea', seat: T1.sam.seat, scale: 1.5, facing: 1, table: { top: T1.table.top },
      sphereR: T1.sphereSam, radii: { give: T1.sphereVis } },
      withAims(o, { give: T1.give, rest: T1.rest, lap: T1.lap, handle: T1.handle, cup: T1.cup, clear: CLEAR_TEA, steam: STEAM_TEA }))),
    // the visitor in the tea room: feet (860, 1560), scale 1.5, facing -1, the sphere r 160; the door handle (870, 1040);
    // over the table the sphere stays clear of the cup (aims.clear)
    visitorTea: (g, o) => figure(g, 'visitor', Object.assign({ pose: 's04_vis_hold', x: VIS_TEA[0], y: VIS_TEA[1], scale: 1.5, facing: -1, sphereR: T1.sphereVis },
      withAims(o, { give: T1.give, handle: STG.door.handle, clear: CLEAR_TEA, steam: STEAM_TEA }))),
    // Sam on the belt: feet (360, 1300), scale 1.15, his sphere r 108; the replays' r 100 (radii.stack); step_off lands at
    // (-20, 1580) (opts.to); the page grows the scale to 1.3 as he lands
    samBelt: (g, o) => figure(g, 'sam', Object.assign({ pose: 's04_sam_conveyor', x: B1.sam.x, y: B1.sam.y, scale: B1.sam.scale, facing: 1,
      sphereR: B1.sphere, radii: { stack: B1.replay.sphere }, to: [B1.floor.x, B1.floor.y] }, o || {})),
    // Sam on the floor in front of the machine, watching: feet (-20, 1580), scale 1.3 (his sphere scaled with him)
    samFloor: (g, o) => figure(g, 'sam', Object.assign({ pose: 's04_sam_watch_belt', x: B1.floor.x, y: B1.floor.y, scale: B1.floor.scale, facing: 1,
      sphereR: B1.sphere * B1.floor.scale / B1.sam.scale }, o || {})),
    // a replay (the visitor as an outline, cream line): feet (700, 1300), facing -1, scale 1.15, r 100, giving at (495, 870)
    replay: (g, o) => figure(g, (o && o.who) || 'visitor', Object.assign({ pose: 's04_vis_give', x: B1.replay.x, y: B1.replay.y, scale: B1.replay.scale,
      facing: -1, outline: C.line, sphereR: B1.replay.sphere }, withAims(o, { give: B1.replay.give }))),
    // research [1]: n 0 (A: seat top (190, 950), desk 832) | 1 (B: (190, 1400), desk 1282); scale 1, feet 200 below the seat
    participant: (g, o) => { o = o || {}; const n = o.n ? 1 : 0;
      return figure(g, n ? 'p1b' : 'p1', Object.assign({ pose: 's04_p1_watch', seat: seatAt(R1.seats[n], R1.feet, R1.scale), table: { top: R1.desks[n] },
        scale: R1.scale, facing: 1 }, o)); },
    // research [2]: the recall seat (250, 1380), desk 1262, scale 1; side 'left' (dwell, p2) | 'right' (reframe, p3) = the
    // split's seats (200 / 650, 1340), desks 1257, scale .7. o.who picks someone else (the brief: p2 can reframe too)
    recall: (g, o) => { o = o || {}; const sp = R2.split, sd = o.side, seat = sd === 'left' ? sp.left : sd === 'right' ? sp.right : R2.seat, sc = sd ? sp.scale : R2.scale;
      return figure(g, o.who || (sd === 'right' ? 'p3' : 'p2'), Object.assign({ pose: sd === 'left' ? 's04_p2_dwell' : sd === 'right' ? 's04_p2_reframe' : 's04_p2_recall',
        seat: seatAt(seat, R2.feet, sc), table: { top: sd ? sp.desk : R2.desk }, scale: sc, facing: 1 }, o)); },
    // the street: n 0-2 = the near three (x 175 / 520 / 860, scale .84, ground 1420, r 48), n 3-4 = the far two (x 330 /
    // 640, scale .5, ground 1120, r 30); o.far forces either; each is a different passer-by (city_a .. city_e)
    passerBy: (g, o) => { o = o || {}; const n = (((o.n || 0) % 5) + 5) % 5, far = o.far != null ? !!o.far : n >= 3;
      const sc = o.scale || (far ? CY.far : CY.near), x = o.x != null ? o.x : far ? CY.farX[n % 2 === 1 ? 0 : 1] : CY.nearX[n % 3];
      const y = o.y != null ? o.y : far ? CY.farGround : CY.ground, f = o.facing != null && o.facing < 0 ? -1 : 1;
      // the hand-over point: half a gap ahead, chest high (the far pair: half their gap)
      const give = [x + f * (far ? (CY.farX[1] - CY.farX[0]) / 2 : CY.gap / 2), y - 330 * sc];
      return figure(g, o.who || CITYS[n], Object.assign({ pose: 's04_city_walk', x, y, scale: sc, facing: f, sphereR: far ? CY.sphereFar : CY.sphere },
        withAims(o, { give }))); }
  };

  // ================================================================== info in the call's coordinates
  function userInfo(g, info) {
    const inv = g.getTransform().inverse(), sc = Math.sqrt(Math.abs(inv.a * inv.d - inv.b * inv.c));
    const cv = (x, y) => { const q = inv.transformPoint(new DOMPoint(x, y)); return [q.x, q.y]; };
    const conv = v => {
      if (Array.isArray(v) && v.length === 2 && typeof v[0] === 'number' && typeof v[1] === 'number') return cv(v[0], v[1]);
      if (Array.isArray(v)) return v.map(conv);
      if (v && typeof v === 'object' && typeof v.x === 'number' && typeof v.y === 'number') {
        const q = cv(v.x, v.y), r = Object.assign({}, v, { x: q[0], y: q[1] });
        for (const f of ['r', 'w', 'h']) if (typeof v[f] === 'number') r[f] = v[f] * sc;
        return r;
      }
      if (v && typeof v === 'object') { const r = {}; for (const kk in v) r[kk] = conv(v[kk]); return r; }
      return v;
    };
    const out = { device: info };
    for (const kk in info) out[kk] = conv(info[kk]);
    return out;
  }
  const hooked = {};
  for (const n in hooks) hooked[n] = (g, o) => userInfo(g, hooks[n](g, o));

  POPP.short04 = Object.assign({
    figure, face, drawingAt, durationOf, userInfo, standInSphere, passDrawings,
    cupHeld: (pose, d) => (CUPHELD[pose] || []).includes(d),
    cast: CAST, city: CITYS.slice(), poses: names.slice(), staging: copy(STG), colors: Object.assign({}, C), SR, banned: bannedOf,
    release: pose => REL[pose] == null ? null : REL[pose],
    loopFrom: pose => LOOPF[pose] == null ? null : LOOPF[pose],
    version: 'v2 2026-12-14'
  }, hooked);
})(typeof window !== 'undefined' ? window : this);
