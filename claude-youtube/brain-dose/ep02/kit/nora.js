/*!
 * kit/nora.js: Brain Dose Ep 02, "Cast: Nora". One woman at 28, at 12 and at about 10, her sung mouths, her poses and
 * her close-ups. Additive: three cast members through POPP.ep02.addCast, poses through POPP.ep02.addPoses (all named
 * e2_n...), four hooks through POPP.ep02.add. Load after pop_world.js, pop_people.js and ep02_kit.js; no other kit
 * file is needed. Sheets (every drawing at film size and at 480 px wide): kit/sheets/nora/01_ages .. 07_close (.png).
 * Colours: POPW.ep02.TOK only, plus the shared rig's own skin '#c98b62' and hair '#3b2a22'. `rec` is the one button
 * at her collar at twelve. No ochre. Deterministic: motion comes from opts.t (s) or opts.drawing, and state options.
 *
 * THE CAST     POPP.ep02.figure(g, 'nora28' | 'nora12' | 'nora10', opts) -> info
 *   Draw all three at the SAME scale (POPP.ep02.SCALE.adult x the set's scale): the children are smaller by their own
 *   proportions. Heights at scale .93: nora28 550 px, nora12 440 (.80), nora10 396 (.72). The hair (blunt fringe with
 *   its notch, the bob, the one strand before her ear) is the same drawing at every age; the faces are not.
 *   nora28  night: cream tee, slate pyjama trousers, bare feet. opts.wear 'day': slate cardigan over cream, dark
 *           trousers, flat shoes (rows 23-25). nora12: the uniform (slate top, cream collar, dark skirt, cream socks,
 *           black shoes) and the red button. nora10: striped cream pyjamas, bare feet.
 *   POPP.ep02.cast.nora12 .top / .bottom / .socks / .shoes and cast.nora28 .skin / .hair.color are what the class and
 *   the sisters follow (kit/family.js reads them at call time).
 *   opts (the shared rig's): x, y (her FEET, page px) · scale · facing 1 | -1 · pose · t (s) | drawing (+ offset) ·
 *     seat (a set's seat anchor {x, y, floor, facing}: for a seated pose, and for e2_n28_rise) · aimF (a page point
 *     {x, y}: what a reaching hand goes to, see each pose) · look 0-1 (above .5 her head is drawn front on) · mod · lw
 *   opts (hers): sing 0..6 | 'breath' | 'rest' | 'smile'   the mouth, and the body with it: on 'breath' the chest and
 *                  shoulders lift and the chin comes up, on the long notes (2, 5, 6) the head tips. Any pose takes it.
 *                  0 Lit · 1 tle · 2 boat · 3 car · 4 ry · 5 me · 6 home. The same shapes at 12 and at 28.
 *                expr 'neutral' | 'calm' | 'polite' | 'smile' | 'happy' | 'relief' | 'held' | 'worry' | 'hurt' |
 *                  'startle' | 'firm' | 'sleep' | 'sleepsmile' (overrides the pose's own face)
 *                eyes 'ahead' | 'back' (the room behind her) | 'down' | 'up' | 'phone' | [dx, dy] (head heights), or an
 *                  eye kind 'dot' | 'wide' | 'half' | 'arc' | 'closed' | 'shut'
 *                mouth 0..6 | 'breath' | 'rest' | 'soft' | 'smile' | 'tight' (overrides sing) · blink true | false
 *                  (with t she blinks by herself, one drawing about every 3.6 s)
 *                wear 'day' (nora28)
 *                phone | ticket | camera: a callback (g, A) that draws the thing she holds, or false to draw nothing.
 *                  With none, the owner's own piece is drawn when its file is loaded (POPW.ep02.phone with
 *                  opts.phoneOpts, .ticket with opts.ticketOpts, .camera), else a plain stand-in. A (page px):
 *                    phone  {x, y (its CENTRE), s (Machine's phone scale: .9 x the set's scale), rot (rad), w, h,
 *                            bottom {x, y}, on: 'hand'}          -> POPW.ep02.phone(g, A.x, A.y, A.s, {rot: A.rot, ...})
 *                    ticket {x, y (its centre), s (.109 x the set's scale: 43.6 x 21.8 px, the size Machine's arm
 *                            holds it at machine s 1.15), rot, w, h}  -> POPW.ep02.ticket(g, A.x, A.y, A.s, {rot: A.rot})
 *                            Her thumb is drawn over it afterwards; if the callback returns the ticket's anchors the
 *                            thumb's tip goes to their `print`.
 *                    camera {x, y (its centre), w, h (98 x 62 px in the master), dir, rot, s}  -> POPW.ep02.camera(g, A,
 *                            {lw (her line), rot, ...opts.cameraOpts})
 *                  thumbTo: what her thumb presses on the phone in her hand: a name of the phone's anchors ('del',
 *                  'send', 'bin', 'recDot', ...) or a page point; default: the name in phoneOpts.press. At thumb 1
 *                  (e2_n28_chair_tap drawing 1) the tip is exactly on it.
 *                  phoneScale, ticketScale, cameraScale multiply those sizes. ticketRot (rad): the ticket's angle in
 *                  the drawing where she takes it (pass machine(...).ticket.rot so nothing turns at the hand-over).
 *   info (page px; every point is an [x, y] array that also has .x and .y):
 *     mouth (the centre of her mouth) · eye · head (the top of her skull) · top (its y) · headH (her head's height)
 *     face, hip, chest, handF, handB, footF, footB (the rig's) · shoulderB, shoulderF (the tops of her shoulders)
 *     button (nora12: the red button's centre, with .r) · headView 'profile' | 'front' · facing · pose
 *     phone, ticket, camera (the A above, when she holds one) · thumb (its tip, on the phone or the ticket)
 *     next (poses that travel: where x goes next, see e2_n28_rise, _carry, _aside)
 *
 * POSES        name: drawings (frames each at 24 fps); loop unless "holds". The default pose is the stand.
 *   Standing
 *     e2_n28_stand   2 (24, 24)  night clothes: guarded, not stiff; one hand holds the other wrist.
 *     e2_n28_day     2 (24, 24)  the same stand, polite face; the default with wear: 'day'.
 *     e2_n12_stand   2 (24, 24)  ROW 1: at the front of the class, hands clasped. She sings when you pass sing.
 *     e2_n12_freeze  3 (4, 24, 24) holds  ROW 1: the laugh. 0 the note stops on "me", 1 frozen with the mouth still
 *                    open, eyes down (the close-up holds this), 2 the mouth shut, the head down.
 *     e2_n10_stand   2 (24, 24)
 *   On the bedroom chair: opts.seat = bedroom anchors.chair {860, 770, floor 930, facing 1}. Any seat 139 to about
 *   265 px above the floor (at scale .93) keeps both feet flat; the set's 160 does. She faces the stand.
 *     e2_n28_chair         2 (24, 24)  ROWS 2, 3: idle, the phone on its stand, hands on her knees.
 *     e2_n28_chair_sing    2 (12, 12)  ROW 2: sits up to sing. Pass sing every frame (POPP.ep02.noraSing).
 *     e2_n28_chair_laugh   4 (4, 10, 8, 24) holds  ROW 2-3: 0 cut off on "me", the mouth open; 1 her eyes go to the
 *                          empty room behind her; 2 the mouth shut; 3 held. Do not pass sing during it.
 *     e2_n28_chair_take    3 (6, 6, 12) holds  the phone off its stand: opts.aimF = anchors.standPhone (drawing 0 draws
 *                          the phone exactly there). Draw the set with phone: false for the whole pose. Ends as _phone.
 *     e2_n28_chair_put     3 (6, 6, 12) holds  the same back: 0 out, 1 on the stand (aimF = anchors.standPhone), 2 her
 *                          hands home (from drawing 2 the set draws the phone again).
 *     e2_n28_chair_phone   2 (24, 24)  ROWS 5, 10: holding the phone, her thumb hovering, shoulders up by her jaw.
 *                          info.phone, info.thumb. The set is drawn with phone: false while she holds it.
 *     e2_n28_chair_tap     3 (2, 6, 8) holds  ROW 10: the tap. 0 the thumb comes down, 1 pressed, 2 off again. Pass
 *                          phoneOpts {press: 'del'} (or thumbTo: 'del') and the pressed thumb lands on DELETE.
 *     e2_n28_chair_drop    4 (4, 4, 6, 24) holds  ROW 10: her shoulders drop a good two inches. 0 before (= _phone),
 *                          1 going, eyes shut, a breath out, 2 past it, 3 settled: 36 px in the master (info.shoulderB),
 *                          9 px with the frame at 480 wide; the phone sinks to her lap with them.
 *     e2_n28_chair_low     2 (24, 24)  after: the loop that follows _drop.
 *     e2_n28_chair_ticket  4 (8, 6, 8, 24) holds  ROW 11: the offered ticket. opts.aimF = machine(...).ticketFree
 *                          (the machine on the bedside table, facing -1, arm 'offer', to {1216, 500}: the ticket then
 *                          clears the phone's top corner and ticketFree is about {1175, 499}, still in her reach; she sits
 *                          forward and leans to it, at the end of her reach). 0 she looks up, 1 her hand goes out,
 *                          2 she has it by its free end (she draws the ticket from here on: give the machine
 *                          hold: false; pass ticketRot), 3 held in front of her, her thumb over the print.
 *     e2_n28_chair_pocket  4 (6, 6, 8, 24) holds  ROW 22: pocketed without a look: her eyes stay ahead. 0 the hand comes
 *                          back with it, 1 half in, 2 in, 3 her hand home.
 *     e2_n28_chair_shake   2 (2, 2)  ROW 36: her hand out towards the phone, shaking: two drawings that alternate.
 *                          opts.aimF optional (the point it hovers short of; default: ahead of her at chest height).
 *     A small breath in: sing: 'breath' on any of these (the chest and shoulders lift, the mouth opens a little).
 *   The phone from the stand to the pillow (rows 35-36). While she carries it the set is drawn with phone: false.
 *     e2_n28_rise       3 (6, 6, 12) holds  up from the chair: opts.seat = anchors.chair. info.next = where she then
 *                       stands (x 988: marks.up).
 *     e2_n28_fetch      2 (8, 12) holds  standing at marks.up: 0 she takes the phone (aimF = anchors.standPhone), 1 it
 *                       is hers, held upright before her chest.
 *     e2_n28_carry      4 (4 each)  the walk with it, two steps. Move x by .145 x 312 x scale a drawing (info.next is
 *                       the x for the next drawing); marks.up to marks.byBed is about 14 drawings. Turn with facing.
 *     e2_n28_bed_place  2 (8, 12) holds  standing at marks.byBed, facing -1: 0 she bends and sets the phone on the
 *                       pillow (aimF = anchors.pillowPhone: its centre, lean and scale are used), 1 her hand comes
 *                       away (from drawing 1 the set draws it: phone: 'pillow').
 *   On the bed by her pillow: opts.seat = bedroom anchors.bedSeat {1686, 656, floor 862, facing -1}. She is turned
 *   to the phone on the pillow and looks down at it; the set is drawn with phone: 'pillow'.
 *     e2_n28_bed_sit     2 (6, 12) holds  coming down onto the bed, seated.
 *     e2_n28_bed         2 (24, 24)  idle.
 *     e2_n28_bed_sing    2 (12, 12)  sings the whole line to the phone: pass sing every frame.
 *     e2_n28_bed_flinch  3 (6, 4, 12) holds  on "me" the laugh comes back: 0 her eyes flick to the room, shoulders up,
 *                        1 they come back, 2 singing still. Keep passing sing: the mouth never stops.
 *     e2_n28_bed_tap     3 (6, 6, 12) holds  one finger to the phone: opts.aimF = the point on its screen (on the
 *                        message screen: phone(...).recDot to stop, .send to send; .del exists only on the recorder;
 *                        an aim left undefined sends the hand to a default point off the phone). 0 over it, 1 pressed, 2 away.
 *     e2_n28_bed_shake   2 (2, 2)  her hand half-way to the phone, shaking (aimF as for _bed_tap).
 *     e2_n28_bed_stay    3 (8, 24, 24) holds  sent: 0 her hand comes home, 1-2 she stays, looking at it.
 *   Daytime, standing (wear: 'day'; rows 24-25)
 *     e2_n28_aside         4 (4, 6, 4, 10) holds  one small polite step aside (back, out of the way): 0 the weight
 *                          goes, 1 the step and a small open hand, 2 the feet together, 3 as she stood. She ends
 *                          .2 x 312 x scale (58 px) behind where she began: start the next play at info.next. Three
 *                          plays = the three steps.
 *     e2_n28_relief        3 (6, 6, 24) holds  the relieved smile: 0 the breath held, 1 let go, 2 the smile.
 *     e2_n28_camera_take   3 (8, 6, 16) holds  a hand gives her the camera before she has moved: opts.aimF = the
 *                          camera's centre as it is held out (the page draws that hand and camera until drawing 2).
 *                          0 she sees it, 1 both hands go out, 2 she has it, in both hands at her chest. info.camera.
 *     e2_n28_camera_up     2 (6, 16) holds  she holds it up: 0 lifting, 1 up at her chin, the relieved smile.
 *     e2_n28_camera_smile  3 (16, 24, 24) holds  the smile held a beat too long: 0 the smile, 1 the eyes have stopped
 *                          smiling, 2 they drop; the mouth still smiles.
 *   Close-up
 *     e2_n_bust            2 (24, 24)  head and shoulders breathing: noraFace's pose (any age).
 *
 * HOOKS
 *   POPP.ep02.noraFace(g, {age: 12 | 28 | 10, x, y, scale, sing, expr, look, eyes, blink, t | drawing, facing, lw, at, buttonR}) -> info
 *     Head and shoulders for the close-up, placed by the MOUTH: (x, y) = the centre of her mouth; scale 1 = a head
 *     540 px tall. At the same x, y, scale the mouth is the same place and size at 12 and at 28 (row 1 to row 2's
 *     match cut), and sing draws the same shape. look: a number is the rig's (above .5 = front on); a name or [dx, dy]
 *     is where her eyes go (= eyes). info as for the figure: mouth (= x, y), eye, head, shoulderB, shoulderF and, at
 *     12, button {x, y, r} (the red button; r is about .07 x the head's height: 37.4 px at scale 1, 150 px left of and
 *     249 px below the mouth). At 12, at: 'button' places her by the button ((x, y) = its centre) and buttonR (px)
 *     scales her so its radius is that: noraFace(g, {age: 12, at: 'button', x: light.x, y: light.y, buttonR: light.r}).
 *   POPP.ep02.noraHand(g, {x, y, scale, rot, layer: 'back' | 'front', thumb: {x, y}, press 0-1, shake, t | drawing, hold, hand, lw})
 *     Her hand round the phone, in two layers so the page draws the phone between them:
 *       const h = noraHand(g, {layer: 'back', x, y, scale, ...}); phone(g, x, y, scale, {...}); noraHand(g, {layer: 'front', ...same});
 *     (x, y), scale, rot = the phone's, as POPW.ep02.phone takes them (its centre; 50 x 100 px at scale 1; or give w, h).
 *     back: the forearm, the palm and the finger backs. front: four fingertips over the phone's left edge and the
 *     thumb, in from the lower right. tips 'edge' (default: the fingertips stop on the phone's rim and bezel, so no word
 *     on the screen is covered) | 'over' (the earlier drawing: they reach about 30% onto the screen). thumb = where its tip
 *     goes, page px (phone(...).del, .send, .bin; default: low on the screen; a rect with h or a circle with r also sets the hover).
 *     press 0 = hovering straight above it (towards the screen's top, by hover px: default half the target's height,
 *     or its r, plus the thumb's pad, so the pad stops at its top edge and its icon and word stay in view; for a bare
 *     point a quarter of a phone button's height plus the pad), 1 = on it. shake (px): the hand and the phone it holds
 *     shift by that much, two drawings alternating (t or drawing): draw the phone at the returned phone {x, y, rot}.
 *     hold: false = the phone is not in her hand (it lies on the pillow, rot = its lean): the back layer draws
 *     nothing; the front layer is her closed hand beside its right edge and the thumb over the screen.
 *     hand: 'left' mirrors it. -> { phone {x, y, s, rot, w, h}, thumb [x, y], press, shake {x, y} }
 *   POPP.ep02.noraBunk(g, {x, y, scale, facing, drawing | t (+ offset), blanket, pillow, lw}) -> { drawing, drawings: 4, head, eye, mouth, hand, feet }
 *     blanket, pillow: token names (default 'plumPale', 'line').
 *     ROW 32: Nora at ten in the top bunk. (x, y) = the mattress line under the middle of her pillow (bunkRoom
 *     anchors.top.head); scale as for any figure; she lies with her feet towards facing (default 1 = right), 364 px
 *     long and 65 px high at scale .93. The set draws the mattress and the pillow first; she, her blanket (plumPale)
 *     and the pillow's edge round her cheek are drawn here. drawing 0 asleep on her side, her face to us (24 frames
 *     with t), 1 rolling over (4), 2 smiling into her pillow (24), 3 one eye open (holds). hand is null from 2 on.
 *   POPP.ep02.noraSing(t, song) -> { sing, syllable, u }
 *     t = seconds from the first syllable; song = {at: [...], len: [...]} in seconds (default: the line at 72 bpm).
 *     sing is what the figure and noraFace take: 'breath' for the .4 s before the line (song.breath), 0..6 while a
 *     syllable sounds, 'rest' between and after.
 */
(function (root) {
  'use strict';
  const POPW = root.POPW, POPP = root.POPP;
  if (!POPW || !POPP || !POPW.ep02 || !POPP.ep02) throw new Error('nora.js: load pop_world.js, pop_people.js and ep02_kit.js first');
  const K = POPW.ep02, E = POPP.ep02, TOK = K.TOK, INK = (POPP.PAL && POPP.PAL.ink) || TOK.ink;
  // skin and hair are the shared rig's own editorial tones (Sam's); every other colour is a POPW.ep02.TOK token
  const SKIN = '#c98b62', HAIR = '#3b2a22';
  const D2R = Math.PI / 180, TAU = Math.PI * 2;
  const clamp = (x, a, b) => Math.max(a, Math.min(b, x));
  const add = (a, b) => [a[0] + b[0], a[1] + b[1]], sub = (a, b) => [a[0] - b[0], a[1] - b[1]], mul = (a, s) => [a[0] * s, a[1] * s];
  const rot = (a, r) => { const c = Math.cos(r), s = Math.sin(r); return [a[0] * c - a[1] * s, a[0] * s + a[1] * c]; };
  const norm = a => { const l = Math.hypot(a[0], a[1]) || 1e-9; return [a[0] / l, a[1] / l]; };
  const isObj = x => x && typeof x === 'object' && !Array.isArray(x);
  function merge(a, b) {
    if (!isObj(b)) return b === undefined ? a : b;
    const o = Object.assign({}, isObj(a) ? a : {});
    for (const k in b) o[k] = isObj(b[k]) && isObj(o[k]) ? merge(o[k], b[k]) : b[k];
    return o;
  }
  const X = merge;
  // the shared rig's key helpers (it does not export them): leg {f, a, b}, arm {h, s, b, r, z}
  const lg = (x, y, a, b, x2) => Object.assign({ f: [x, y], a: a || 0, b: b == null ? 1 : b }, x2);
  // (every arm key is whole: it clears what a key it is merged over may have set: a knee, an aim, a held hand's shape)
  const am = (x, y, s, b, r, z, x2) => Object.assign({ h: [x, y], s: s || 'relax', b: b == null ? -1 : b, r: r || 0, z: z || 'front', kn: null, ko: null, at: null, ao: null, hs: null, ra: null, lead: 0, up: 0 }, x2);

  // ------------------------------------------------------------------ paths (as the shared rig draws them)
  function blob(pts, tension) {
    const path = new Path2D(), n = pts.length, k = (tension == null ? 1 : tension) / 6;
    path.moveTo(pts[0][0], pts[0][1]);
    for (let i = 0; i < n; i++) {
      const p0 = pts[(i - 1 + n) % n], p1 = pts[i], p2 = pts[(i + 1) % n], p3 = pts[(i + 2) % n];
      const c1 = p1[2] ? p1 : [p1[0] + (p2[0] - p0[0]) * k, p1[1] + (p2[1] - p0[1]) * k];
      const c2 = p2[2] ? p2 : [p2[0] - (p3[0] - p1[0]) * k, p2[1] - (p3[1] - p1[1]) * k];
      path.bezierCurveTo(c1[0], c1[1], c2[0], c2[1], p2[0], p2[1]);
    }
    path.closePath(); return path;
  }
  function curve(pts, tension) {
    const path = new Path2D(), n = pts.length, k = (tension == null ? 1 : tension) / 6;
    path.moveTo(pts[0][0], pts[0][1]);
    if (n === 2) { path.lineTo(pts[1][0], pts[1][1]); return path; }
    for (let i = 0; i < n - 1; i++) {
      const p0 = pts[Math.max(0, i - 1)], p1 = pts[i], p2 = pts[i + 1], p3 = pts[Math.min(n - 1, i + 2)];
      const c1 = p1[2] ? p1 : [p1[0] + (p2[0] - p0[0]) * k, p1[1] + (p2[1] - p0[1]) * k];
      const c2 = p2[2] ? p2 : [p2[0] - (p3[0] - p1[0]) * k, p2[1] - (p3[1] - p1[1]) * k];
      path.bezierCurveTo(c1[0], c1[1], c2[0], c2[1], p2[0], p2[1]);
    }
    return path;
  }
  const seg = (a, b) => { const p = new Path2D(); p.moveTo(a[0], a[1]); p.lineTo(b[0], b[1]); return p; };
  function ell(x, y, rx, ry, r) { const p = new Path2D(); r = r || 0; p.moveTo(x + Math.cos(r) * rx, y + Math.sin(r) * rx); p.ellipse(x, y, Math.abs(rx), Math.abs(ry), r, 0, TAU); p.closePath(); return p; }
  const circ = (x, y, r) => ell(x, y, r, r, 0);
  function capsule(a, b, ra, rb) {
    const path = new Path2D(), d = sub(b, a), L = Math.hypot(d[0], d[1]) || 1e-6, an = Math.atan2(d[1], d[0]);
    const s = Math.asin(clamp((ra - rb) / L, -0.99, 0.99)), a0 = an + Math.PI / 2 - s, a1 = an + 3 * Math.PI / 2 + s;
    path.moveTo(a[0] + Math.cos(a0) * ra, a[1] + Math.sin(a0) * ra);
    path.arc(a[0], a[1], ra, a0, a1); path.arc(b[0], b[1], rb, an - Math.PI / 2 + s, an + Math.PI / 2 - s);
    path.closePath(); return path;
  }
  // a pen in a local frame: flat fills with the rig's ink outline, ink lines (widths in units of the figure's line)
  function Pen(g, lw) { this.g = g; this.lw = lw; }
  Pen.prototype.shape = function (paths, col, ol) {
    const g = this.g; paths = Array.isArray(paths) ? paths : [paths];
    if (ol) { g.strokeStyle = INK; g.lineWidth = this.lw * 2 * ol; for (const p of paths) g.stroke(p); }
    g.fillStyle = col; for (const p of paths) g.fill(p);
  };
  Pen.prototype.line = function (path, w, col) { const g = this.g; g.strokeStyle = col || INK; g.lineWidth = this.lw * (w || 1); g.stroke(path); };
  Pen.prototype.dot = function (x, y, r, col) { const g = this.g; g.fillStyle = col || INK; g.fill(circ(x, y, r)); };
  // draw in a frame M (a DOMMatrix: local units -> canvas px); lwPx = the ink line in canvas px
  function inFrame(g, M, lwPx, fn) {
    g.save(); g.setTransform(M); g.lineJoin = 'round'; g.lineCap = 'round';
    const k = Math.sqrt(Math.abs(M.a * M.d - M.b * M.c)) || 1;
    const r = fn(new Pen(g, lwPx / k)); g.restore(); return r;
  }
  const mpt = (M, q) => { const r = M.transformPoint(new DOMPoint(q[0], q[1])); return [r.x, r.y]; };

  // ------------------------------------------------------------------ the three models
  // One woman at three ages. The hair (the blunt fringe with its notch, the bob, the one loose strand in front of her
  // ear) is the same drawing at every age; the FACE and the proportions are not. A child is not a small adult: at 12
  // her head is about a fifth of her height and her legs are short for her body, at 10 a little more so; the face is
  // rounder in the cheek and softer in the jaw, the nose shorter and smaller, the eye larger and set lower, the neck
  // shorter, and there is no line under the eye or beside the smile. Heights (top of the skull, rig units at scale 1):
  // 592 at 28 (the family's adult), x POPP.ep02.SCALE.nora12 = 474 at 12, x SCALE.nora10 = 426 at 10.
  const BASE = { ep: 2, expr: 'neutral', skin: SKIN, face: { nose: 'button', ear: 0, brow: 0 }, hair: { type: 'none', color: HAIR }, acc: {}, over: {} };
  const N28 = merge(BASE, { id: 'nora28', name: 'Nora, 28', age: 28, seed: 131, stand: 'e2_n28_stand', standDay: 'e2_n28_day',
    head: 66, neck: 19, neckW: 22, torso: 177, leg: 312, arm: 272, ankle: 23, hipW: 25, shW: 45, hand: 60, shoe: 100,
    body: { hip: 49, waist: 42, chest: 45, sh: 46, belly: 2, bust: 8 },
    legW: { thigh: 46, knee: 29, calf: 32, ankle: 19 }, armW: { up: 27, el: 22, fo: 24, wr: 18 },
    top: { type: 'tee', color: TOK.cream, ease: 30, sleeve: .44, sleeveEase: 24 },
    bottom: { type: 'wide', color: TOK.slate, w: [66, 58, 58], cuff: 0 },
    shoes: { type: 'sock', color: SKIN, shade: SKIN }, barefoot: 1 });
  // daytime (the solos, the choir, the birthdays): the same cream top under a slate cardigan, dark trousers, flat shoes
  const N28D = merge(N28, { barefoot: 0,
    top: { type: 'cardigan', color: TOK.slate, inner: TOK.cream, sleeve: .97, ease: 22, sleeveEase: 12, hem: -.2, buttons: TOK.cream, pocket: 0 },
    bottom: { type: 'wide', color: TOK.nightDeep, w: [60, 50, 48], cuff: 0, lines: TOK.slate },
    shoes: { type: 'loafer', color: TOK.ink, sole: TOK.ink } });
  const N12 = merge(BASE, { id: 'nora12', name: 'Nora, 12', age: 12, seed: 137, stand: 'e2_n12_stand',
    head: 78, neck: 8, neckW: 20, torso: 146, leg: 226, arm: 204, ankle: 18, hipW: 20, shW: 37, hand: 52, shoe: 82,
    body: { hip: 38, waist: 34, chest: 36, sh: 38 },
    legW: { thigh: 31, knee: 22, calf: 24, ankle: 16 }, armW: { up: 22, el: 18, fo: 19, wr: 15 },
    top: { type: 'tee', color: TOK.slate, ease: 16, sleeve: .97, sleeveEase: 10 },
    bottom: { type: 'skirt', color: TOK.nightDeep, hem: .5 },
    socks: { color: TOK.cream, h: .34 },
    shoes: { type: 'loafer', color: TOK.ink, sole: TOK.ink }, uniform: 1 });
  const N10 = merge(BASE, { id: 'nora10', name: 'Nora, about 10', age: 10, seed: 139, stand: 'e2_n10_stand',
    head: 77, neck: 6, neckW: 19, torso: 134, leg: 194, arm: 184, ankle: 17, hipW: 19, shW: 35, hand: 50, shoe: 78,
    body: { hip: 36, waist: 33, chest: 34, sh: 36 },
    legW: { thigh: 29, knee: 21, calf: 23, ankle: 16 }, armW: { up: 21, el: 17, fo: 18, wr: 15 },
    top: { type: 'tee', color: TOK.cream, ease: 22, sleeve: .95, sleeveEase: 14, stripe: TOK.slate },
    bottom: { type: 'wide', color: TOK.cream, w: [46, 40, 40], cuff: 0, stripe: TOK.slate },
    shoes: { type: 'sock', color: SKIN, shade: SKIN }, barefoot: 1, stripes: 1 });
  const specFor = (spec, o) => spec.id === 'nora28' && o.wear === 'day' ? N28D : spec;

  // ------------------------------------------------------------------ the head (units of head height; origin = the base
  // of the skull; profile: +x = the way she faces; +y down). The rig draws no head for her (its body pass gets a head
  // of no size); this one sits on the rig's neck, at the rig's head point and angle.
  const FACE = {
    28: { skull: [[-.20, .02], [-.42, -.28], [-.44, -.62], [-.28, -.92], [.02, -1.02], [.28, -.92], [.38, -.72], [.40, -.56], [.385, -.32], [.37, -.16], [.305, -.02], [.08, .05]],
      nose: [[.36, -.565], [.52, -.445], [.508, -.335], [.375, -.31]], eye: [.22, -.56, .050], brow: [-.118, 1.3, .115], under: 1, tick: 1, lash: 1,
      front: { k: [1, 1], ex: .15, ey: -.54, chin: .10, nose: .04 } },
    12: { skull: [[-.20, .02], [-.42, -.28], [-.45, -.62], [-.29, -.93], [.02, -1.03], [.29, -.94], [.398, -.74], [.418, -.56], [.415, -.37], [.398, -.20], [.305, -.045], [.08, .045]],
      nose: [[.39, -.47], [.482, -.418], [.476, -.352], [.395, -.335]], eye: [.238, -.50, .057], brow: [-.128, 1.08, .145], under: 0, tick: 0, lash: 1,
      front: { k: [1.04, .99], ex: .16, ey: -.485, chin: .085, nose: .03 } },
    10: { skull: [[-.20, .02], [-.42, -.28], [-.455, -.62], [-.29, -.935], [.02, -1.035], [.295, -.945], [.402, -.74], [.424, -.555], [.424, -.36], [.404, -.20], [.305, -.05], [.08, .042]],
      nose: [[.395, -.455], [.474, -.41], [.468, -.354], [.40, -.34]], eye: [.242, -.488, .061], brow: [-.132, 1.02, .152], under: 0, tick: 0, lash: 1,
      front: { k: [1.06, .985], ex: .165, ey: -.475, chin: .08, nose: .026 } }
  };
  const SKULL_F = [[-.30, .02], [-.40, -.24], [-.43, -.60], [-.32, -.92], [0, -1.03], [.32, -.92], [.43, -.60], [.40, -.24], [.30, .02], [0, .10]];
  const skullPts = (F, jaw) => F.skull.map(q => {
    let x = q[0], y = q[1];
    if (jaw && q[0] > 0 && q[1] > -.22) { y += jaw * (q[1] > -.1 ? 1 : .45); x -= jaw * .2; }   // the jaw drops on an open vowel
    return [x, y];
  });
  const HAIR_P = [[.455, -.80, 1], [.475, -.92], [.33, -1.055], [.03, -1.115], [-.30, -1.05], [-.515, -.78], [-.56, -.36], [-.565, -.06], [-.61, .075, 1],
    [-.40, .095], [-.17, .06, 1], [-.135, -.22], [-.07, -.52], [.06, -.69], [.21, -.745], [.262, -.752, 1], [.285, -.815, 1], [.31, -.762, 1]];
  const STRAND_P = [[-.035, -.70], [.04, -.53], [.035, -.37], [.07, -.255, 1], [-.003, -.36], [-.013, -.53], [-.095, -.66]];
  const HAIR_F = [[-.50, .085, 1], [-.545, -.50], [-.42, -.95], [0, -1.14], [.42, -.95], [.545, -.50], [.50, .085, 1], [.335, .06, 1], [.365, -.30], [.335, -.66],
    [.30, -.775], [.10, -.752], [.062, -.755, 1], [.04, -.815, 1], [.015, -.76, 1], [-.30, -.775], [-.335, -.66], [-.365, -.30], [-.335, .06, 1]];
  const STRAND_F = [[-.34, -.70], [-.275, -.52], [-.262, -.36], [-.225, -.25, 1], [-.305, -.36], [-.322, -.52], [-.40, -.64]];
  const HAIR_B = [[-.50, .085, 1], [-.545, -.50], [-.42, -.95], [0, -1.14], [.42, -.95], [.545, -.50], [.50, .085, 1], [0, .12]];
  const MC = [.285, -.172], MCF = [0, -.18];   // the mouth's centre, profile and front: the same at every age

  // the sung mouths, one per syllable of "Lit-tle boat, car-ry me home" (w half-width, up / dn above and below the
  // centre, lift = how far the corners sit above it; o = a round mouth [rx, ry]; jaw = how far the chin drops)
  const SUNG = [
    { w: .080, up: .034, dn: .030, lift: .022, teeth: 1, jaw: .012 },   // 0 Lit
    { w: .052, up: .024, dn: .020, lift: .016, jaw: .004 },             // 1 tle
    { o: [.040, .060], jaw: .034 },                                     // 2 boat (long)
    { w: .082, up: .052, dn: .085, lift: .030, teeth: 1, jaw: .058 },   // 3 car
    { w: .095, up: .034, dn: .024, lift: .030, teeth: 1, jaw: .010 },   // 4 ry
    { w: .105, up: .030, dn: .052, lift: .034, teeth: 1, jaw: .024 },   // 5 me (long: the note the laugh lands on)
    { o: [.038, .046], jaw: .028 }];                                    // 6 home (long)
  const BREATH = { o: [.027, .035], jaw: .012 };
  function openMouth(m, c, front, k) {
    if (m.o) return ell(c[0] + (front ? 0 : .012 * k), c[1], m.o[0] * k * (front ? 1.1 : 1), m.o[1] * k, 0);
    const wb = m.w * k * (front ? 1.12 : 1), wf = m.w * k * (front ? 1.12 : .80), mx = c[0] + (wf - wb) / 2;   // profile: the far half is foreshortened
    return blob([[c[0] - wb, c[1] - m.lift * k], [mx, c[1] - m.up * k], [c[0] + wf, c[1] - m.lift * k], [c[0] + wf * .86, c[1] + m.dn * k * .45], [mx, c[1] + m.dn * k], [c[0] - wb * .86, c[1] + m.dn * k * .45]]);
  }
  function drawMouth(pen, m, front, k, tick) {
    const c = front ? MCF : MC, g = pen.g, sx = front ? 1.15 : 1, P = (x, y) => [c[0] + x * k * sx, c[1] + y * k];
    if (isObj(m)) {
      const path = openMouth(m, c, front, k);
      pen.shape([path], TOK.ink, 1);
      if (m.teeth) { g.save(); g.clip(path); g.translate(0, -(m.up + m.dn) * k * .68); g.fillStyle = TOK.line; g.fill(path); g.restore(); }
      return;
    }
    if (m === 'smile') {
      if (front) { pen.line(curve([P(-.10, -.03), P(0, .026), P(.10, -.03)]), 1.1); if (tick) for (const s of [-1, 1]) pen.line(seg(P(s * .108, -.05), P(s * .096, -.024)), .9); }
      else { pen.line(curve([P(-.105, -.032), P(-.02, .024), P(.07, -.03)]), 1.1); if (tick) pen.line(seg(P(-.113, -.052), P(-.099, -.024)), .9); }
    } else if (m === 'soft') pen.line(front ? curve([P(-.075, -.012), P(0, .012), P(.075, -.012)]) : curve([P(-.07, -.012), P(-.005, .012), P(.06, -.014)]), 1.05);
    else if (m === 'tight') pen.line(front ? curve([P(-.06, .004), P(-.02, -.01), P(.02, .006), P(.06, -.006)]) : curve([P(-.06, .004), P(-.025, -.01), P(.012, .006), P(.05, -.008)]), 1.15);
    else pen.line(front ? seg(P(-.07, 0), P(.07, 0)) : curve([P(-.065, .002), P(0, .007), P(.06, -.006)]), 1.1);
  }
  // the part of a disc below a chord d from its centre (a pupil under a lid)
  function lidDot(pen, cx, cy, r, d) {
    const t = Math.asin(clamp(d / r, -1, 1)), p = new Path2D();
    p.moveTo(cx + Math.cos(t) * r, cy + Math.sin(t) * r); p.arc(cx, cy, r, t, Math.PI - t, false); p.closePath(); pen.g.fillStyle = INK; pen.g.fill(p);
  }
  // one eye: 'dot' | 'wide' | 'half' (under a lid) | 'arc' (a happy eye) | 'closed' (asleep) | 'shut' (a blink);
  // gz [dx, dy] slides the pupil (dx < 0 = behind her); sx mirrors for the far eye of a front face
  function drawEye(pen, kind, x, y, r, sx, gz, lash) {
    const X_ = d => x + sx * d;
    if (kind === 'arc') pen.line(curve([[X_(-.07), y + .03], [x, y - .035], [X_(.07), y + .03]]), 1.15);
    else if (kind === 'closed') pen.line(curve([[X_(-.07), y - .012], [x, y + .03], [X_(.07), y - .012]]), 1.15);
    else if (kind === 'shut') pen.line(seg([X_(-.07), y + .006], [X_(.07), y + .012]), 1.15);
    else if (kind === 'half') { lidDot(pen, X_(.005), y + .02, r, -.012); pen.line(seg([X_(-.09), y + .006], [X_(.09), y + .01]), 1.3); }
    else {
      const dx = gz ? gz[0] : 0, dy = gz ? gz[1] : 0;
      pen.dot(X_(dx), y + dy, r * (kind === 'wide' ? 1.22 : 1));
      if (gz && (Math.abs(dx) > .012 || Math.abs(dy) > .012)) pen.line(curve([[X_(-.088), y - .03], [x, y - .062], [X_(.088), y - .036]]), 1);   // the lid shows when the eye turns
      if (lash) pen.line(seg([X_(.035), y - .042], [X_(.085), y - .078]), .9);   // one lash
    }
  }
  // faces: eye, brow lifts [outer, middle, inner] (negative = up), mouth, gaze
  const GAZE = { ahead: null, back: [-.046, .012], down: [.012, .03], up: [.006, -.026], phone: [.02, .026] };
  const FACES = {
    neutral: { eye: 'dot', brow: [0, 0, 0], mouth: 'rest' },
    calm: { eye: 'dot', brow: [0, 0, .005], mouth: 'soft' },
    polite: { eye: 'dot', brow: [0, -.014, -.034], mouth: 'soft' },
    smile: { eye: 'dot', brow: [-.012, -.022, -.012], mouth: 'smile' },
    happy: { eye: 'arc', brow: [-.03, -.04, -.02], mouth: 'smile' },
    relief: { eye: 'arc', brow: [.012, -.02, -.06], mouth: 'smile' },
    held: { eye: 'dot', brow: [.0, -.012, -.05], mouth: 'smile' },          // the smile a beat too long: the eye has stopped smiling
    worry: { eye: 'dot', brow: [.02, -.02, -.08], mouth: 'tight' },
    hurt: { eye: 'dot', brow: [.022, -.012, -.075], mouth: 'tight', gaze: 'back' },
    startle: { eye: 'wide', brow: [-.05, -.08, -.07], mouth: 5 },            // the laugh lands: stopped on "me"
    firm: { eye: 'dot', brow: [-.005, .01, .03], mouth: 'rest' },
    sleep: { eye: 'closed', brow: [.01, .012, .01], mouth: 'rest' },
    sleepsmile: { eye: 'closed', brow: [.0, -.01, -.01], mouth: 'smile' }
  };
  function faceState(ch, p, o) {
    const F = FACES[o.expr || p.expr] || FACES.neutral;
    const st = { eye: F.eye, brow: F.brow.slice(), mouth: typeof F.mouth === 'number' ? SUNG[F.mouth] : F.mouth, gaze: GAZE[F.gaze] || null, jaw: 0, mk: 1 };
    const eyes = o.eyes != null ? o.eyes : o.expr && F.gaze ? null : p.eyes;
    if (eyes != null) { if (Array.isArray(eyes)) st.gaze = eyes; else if (eyes in GAZE) st.gaze = GAZE[eyes]; else st.eye = eyes; }
    if (p.mouth != null && !o.expr) st.mouth = typeof p.mouth === 'number' ? SUNG[p.mouth] : p.mouth === 'breath' ? BREATH : p.mouth;
    const sing = o.sing != null ? o.sing : p.sing;
    if (sing === 'breath') { st.mouth = BREATH; st.brow = st.brow.map(v => v - .02); }
    else if (sing === 'smile') st.mouth = 'smile';
    else if (sing === 'rest') st.mouth = 'rest';
    else if (sing != null && SUNG[sing | 0]) { st.mouth = SUNG[sing | 0]; if (sing === 2 || sing === 5 || sing === 6) st.brow = st.brow.map(v => v - .016); }
    if (o.mouth != null) st.mouth = typeof o.mouth === 'number' ? SUNG[o.mouth] : o.mouth === 'breath' ? BREATH : o.mouth;
    if (isObj(st.mouth)) st.jaw = st.mouth.jaw || 0;
    if (o.mouthK) st.mk = o.mouthK;
    const fr = o.t != null ? Math.floor(o.t * 12 + 1e-6) + (o.offset || 0) : null;
    if (o.blink === true || (o.blink == null && fr != null && (fr + ch.seed * 7) % 43 === 0 && st.eye !== 'arc' && st.eye !== 'closed')) st.eye = 'shut';
    return st;
  }
  function headProfile(pen, ch, st) {
    const F = FACE[ch.age], e = F.eye, b = st.brow, bw = F.brow;
    pen.shape([blob(skullPts(F, st.jaw)), blob(F.nose)], ch.skin, 0);
    pen.line(curve([F.nose[2], F.nose[3], [F.nose[3][0] - .04, F.nose[3][1] - .02]]), .9);
    drawEye(pen, st.eye, e[0], e[1], e[2], 1, st.gaze, F.lash);
    if (F.under) pen.line(curve([[e[0] - .055, e[1] + .088], [e[0] + .005, e[1] + .104], [e[0] + .06, e[1] + .09]]), .7);   // 2 a.m.: grown, and tired
    drawMouth(pen, st.mouth, false, st.mk, F.tick);
    pen.shape([blob(HAIR_P)], HAIR, 0);
    pen.shape([blob(STRAND_P)], HAIR, 0);
    pen.line(curve([[bw[2], e[1] + bw[0] + .006 + b[0]], [.215, e[1] + bw[0] - .022 + b[1]], [.322, e[1] + bw[0] - .006 + b[2]]]), bw[1]);
  }
  function headFront(pen, ch, st, eyes) {
    const F = FACE[ch.age], f = F.front, b = st.brow, ey = f.ey, ex = f.ex, r = F.eye[2];
    pen.shape([blob(SKULL_F.map(q => [q[0] * (q[1] > -.7 ? f.k[0] : 1), q[1] > .05 ? f.chin : q[1] * (q[1] > -.3 ? f.k[1] : 1)]))], ch.skin, 0);
    const kinds = eyes || [st.eye, st.eye];
    for (const sx of [-1, 1]) {
      drawEye(pen, kinds[sx < 0 ? 0 : 1], sx * ex, ey, r, sx, st.gaze ? [st.gaze[0] * sx, st.gaze[1]] : null, F.lash);
      pen.line(curve([[sx * (ex + .085), ey + F.brow[0] - .014 + b[0]], [sx * ex, ey + F.brow[0] - .044 + b[1]], [sx * (ex - .075), ey + F.brow[0] - .018 + b[2]]]), F.brow[1]);
      if (F.under) pen.line(curve([[sx * (ex - .06), ey + .09], [sx * ex, ey + .104], [sx * (ex + .06), ey + .09]]), .7);
    }
    pen.line(curve([[-f.nose, -.335], [0, -.318], [f.nose, -.335]]), 1);
    drawMouth(pen, st.mouth, true, st.mk, F.tick);
    pen.shape([blob(HAIR_F)], HAIR, 0);
    pen.shape([blob(STRAND_F)], HAIR, 0);
  }
  function headBack(pen) { pen.shape([blob(HAIR_B)], HAIR, 0); }

  // ------------------------------------------------------------------ the torso's own frame (rig units from the pelvis):
  // the rig's spine for this key, so a collar, a button or a stripe sits where the rig drew the top
  function torsoOf(ch, p) {
    const k = p.tst || 1, T = ch.torso * (p.tsy || 1) * k, w = 1 / Math.sqrt(k);
    const lean = (p.lean || 0) * D2R, lt = lean + (p.bend || 0) * D2R, arch = p.arch || 0;
    const up = [Math.sin(lean), -Math.cos(lean)], fw = [Math.cos(lean), Math.sin(lean)], upT = [Math.sin(lt), -Math.cos(lt)];
    const chest = p.bend ? add(mul(up, T * .5), mul(upT, T * .5)) : mul(up, T);
    const ctl = p.bend ? add(mul(up, T * .5), mul(fw, 2 * arch * T)) : add(mul(chest, .5), mul(fw, 2 * arch * T));
    const quad = s => { const u = 1 - s; return [2 * u * s * ctl[0] + s * s * chest[0], 2 * u * s * ctl[1] + s * s * chest[1]]; };
    const t0 = norm(ctl), t1 = norm(sub(chest, ctl));
    const spine = s => s < 0 ? mul(t0, s * T) : s > 1 ? add(chest, mul(t1, (s - 1) * T)) : quad(s);
    const stan = s => s <= 0 ? t0 : s >= 1 ? t1 : norm(sub(quad(Math.min(1, s + .02)), quad(Math.max(0, s - .02))));
    const at = (s, wd, c) => { const q = spine(s), t = stan(s), r = [q[0] - t[1] * wd, q[1] + t[0] * wd]; if (c) r.push(1); return r; };
    return { at, T, turn: p.turn == null ? .2 : p.turn, w };
  }
  // Nora at 12: the cream collar, the placket, and the buttons: the one at the collar is the film's red button
  function uniform(pen, ch, p) {
    const S = torsoOf(ch, p), at = S.at, cw = ch.neckW, off = ch.body.sh * S.w * .5 * S.turn;
    const cl = blob([at(1.035, -cw * .62, 1), at(.94, -cw * .12 + off * .35, 1), at(.965, -cw * .95 + off * .1)]);
    const cr = blob([at(1.035, cw * .62 + off * .35, 1), at(.94, cw * .22 + off * .5, 1), at(.965, cw * 1.05 + off * .45)]);
    const cx = off * .42 + cw * .05;
    pen.line(curve([at(.93, cx), at(.76, cx + 1), at(.58, cx + 1)]), .8);
    pen.shape(S.turn > .75 ? [cr] : [cl, cr], TOK.cream, 1);
    for (const s of [.74, .61]) pen.shape([circ(...at(s, cx + 1), 4)], TOK.cream, .45);
    const bc = at(.875, cx + .5), r = 5.4;
    pen.shape([circ(bc[0], bc[1], r)], TOK.rec, .45);
    return { c: bc, r };
  }
  // Nora at 10: slate stripes down the pyjama top
  function stripes(pen, ch, p) {
    const S = torsoOf(ch, p), at = S.at, b = ch.body, e = ch.top.ease || 14, kF = 1 - .2 * S.turn, kB = 1 - .38 * S.turn, g = pen.g;
    const rows = [[-.12, (b.waist + e - 2) * 1, 1], [.6, b.chest + e - 4], [.82, b.chest + e], [.95, b.sh + e * .6], [1.02, b.sh * .7], [1.05, ch.neckW * .62]];
    const F = rows.map(r => at(r[0], r[1] * S.w * kF, r[2])), B = rows.map(r => at(r[0], -r[1] * S.w * kB, r[2]));
    g.save(); g.clip(blob(F.concat(B.reverse())));
    const off = b.sh * .5 * S.turn;
    for (let x = -70; x <= 70; x += 11.5) pen.line(curve([-.12, .2, .5, .8, .955].map(s => at(s, x + off * .5))), 1.25, TOK.slate);
    g.restore();
  }

  // bare feet: the rig's socked foot in her skin, redrawn here without the sock's cuff and with toes (the same outline,
  // only below the trouser hem, so the pyjama leg still falls over the ankle)
  function ik(S, E2, l1, l2, bend) {
    const d = sub(E2, S); let c = Math.hypot(d[0], d[1]);
    const dh = c > 1e-6 ? mul(d, 1 / c) : [0, 1], n = [dh[1], -dh[0]];
    if (c >= l1 + l2 - 0.5) return add(S, mul(d, l1 / (l1 + l2)));
    c = Math.max(c, Math.abs(l1 - l2) + 1);
    const A = Math.acos(clamp((l1 * l1 + c * c - l2 * l2) / (2 * l1 * c), -1, 1));
    return add(S, add(mul(dh, l1 * Math.cos(A)), mul(n, (bend || 1) * l1 * Math.sin(A))));
  }
  function bareFeet(g, Mt, lwPx, ch, p, info) {
    const inv = Mt.inverse(), L = ch.leg, k = ch.shoe, G = ch.ankle, w = ch.legW.ankle * .56;
    const lean = (p.lean || 0) * D2R, pa = rot([Math.cos(lean), Math.sin(lean)], (p.ptilt || 0) * D2R);
    const hk = ch.hipW / Math.sqrt(p.tst || 1) * (1 - .7 * (p.turn == null ? .2 : p.turn));
    for (const s of (p.legs === 'BF' ? ['B', 'F'] : ['F', 'B'])) {
      const q = p['l' + s] || (s === 'F' ? { f: [.1, 0] } : {}), ankD = info['foot' + s], ank = mpt(inv, ankD);
      const hip = s === 'B' ? mul(pa, -hk) : mul(pa, hk * .95), sx = Math.sign(ank[0] - hip[0]) || 1, dk = add(hip, [sx * L * .49, L * .08]);
      const f = q.f || [0, 0];
      const knee = q.k ? add(ank, [(q.k[0] - f[0]) * L, (q.k[1] - f[1]) * L])
        : p.seat && Math.hypot(ank[0] - dk[0] - sx * L * (.08 + (q.sw || 0)), ank[1] - dk[1] - L * .49) < 1 ? dk : ik(hip, ank, L * .5, L * .5, q.b == null ? 1 : q.b);
      const a = q.a || 0, u = rot(norm(sub(knee, ank)), -a * D2R), n = [-u[1], u[0]];
      const at = (s2, t) => [u[0] * s2 * k + n[0] * t * w, u[1] * s2 * k + n[1] * t * w];
      inFrame(g, new DOMMatrix([Mt.a, Mt.b, Mt.c, Mt.d, ankD[0], ankD[1]]).rotate(a), lwPx, pen => {
        const c0 = mul(u, .045 * k), R = 4 * k, gg = pen.g, cl = new Path2D();
        cl.moveTo(c0[0] + n[0] * R, c0[1] + n[1] * R); cl.lineTo(c0[0] - n[0] * R, c0[1] - n[1] * R);
        cl.lineTo(c0[0] - n[0] * R - u[0] * R, c0[1] - n[1] * R - u[1] * R); cl.lineTo(c0[0] + n[0] * R - u[0] * R, c0[1] + n[1] * R - u[1] * R); cl.closePath();
        gg.save(); gg.clip(cl);
        pen.shape([blob([at(.40, 1), at(.02, 1.04), [.22 * k, G - .165 * k], [.40 * k, G - .115 * k], [.52 * k, G - .125 * k], [.615 * k, G - .065 * k],
          [.58 * k, G - .005 * k], [.40 * k, G], [.14 * k, G - .014 * k], [-.10 * k, G], [-.16 * k, G - .03 * k], [-.175 * k, G - .10 * k], at(-.03, -1.05), at(.40, -1)])], ch.skin, 1);
        gg.restore();
        pen.line(seg([.478 * k, G - .122 * k], [.486 * k, G - .078 * k]), .75);   // toes
        pen.line(seg([.538 * k, G - .116 * k], [.544 * k, G - .07 * k]), .75);
      });
    }
  }

  // the tops of her shoulders for this key (rig units from the pelvis): the rig's shoulder joints, lifted to the cloth
  function shouldersOf(ch, p) {
    const S = torsoOf(ch, p), T = S.T, tk = p.tuck || 0, shrA = p.shrug || 0;
    const shr = (shrA > .4 ? .4 + (shrA - .4) * .12 : shrA) * .17 * T;
    const lt = ((p.lean || 0) + (p.bend || 0)) * D2R, upT = [Math.sin(lt), -Math.cos(lt)], sa = rot([Math.cos(lt), Math.sin(lt)], (p.tilt || 0) * D2R);
    const sk = ch.shW * S.w * (1 - .78 * S.turn) * (1 - .24 * tk), c = add(S.at(.92, 0), mul(upT, shr - tk * .035 * T));
    const up = q => q && q.up ? mul(upT, q.up * .17 * T) : [0, 0], top = [0, -ch.armW.up * .62];
    return { B: add(add(sub(c, mul(sa, sk)), up(p.aB)), top), F: add(add(add(c, mul(sa, sk * .92)), up(p.aF)), top) };
  }

  // ------------------------------------------------------------------ what she holds (page px). The phone, the ticket
  // and the camera belong to other owners: the page passes a callback and gets the same placement back in info; with
  // no callback a plain stand-in is drawn (the phone is Sets' plain phone, so it matches the one on the stand).
  const TICKET_S = .109, CAMERA_S = .41;   // the ticket (400 x 200 at s 1: the size Machine's arm holds it at machine s 1.15) and the camera (240 x 152 at s 1), in a master at figure scale .93
  const skinCaps = (g, lw, skin, caps) => { g.lineJoin = 'round'; g.lineCap = 'round'; g.strokeStyle = INK; g.lineWidth = lw * 2; for (const c of caps) g.stroke(c); g.fillStyle = skin; for (const c of caps) g.fill(c); };
  function phoneFallback(g, a, lw) {
    g.save(); g.translate(a.x, a.y); g.rotate(a.rot); g.scale(a.s, a.s); g.lineJoin = 'round'; g.lineWidth = lw / a.s;
    g.beginPath(); g.roundRect(-25, -50, 50, 100, 6); g.fillStyle = TOK.ink; g.fill(); g.strokeStyle = TOK.line; g.stroke();
    g.beginPath(); g.roundRect(-20, -44, 40, 80, 4); g.fillStyle = TOK.paper; g.fill();
    g.restore();
  }
  function ticketFallback(g, a, lw) {
    g.save(); g.translate(a.x, a.y); g.rotate(a.rot); g.lineJoin = 'round'; g.lineWidth = lw * .9;
    g.beginPath(); g.roundRect(-a.w / 2, -a.h / 2, a.w, a.h, a.h * .08); g.fillStyle = TOK.ticket; g.fill(); g.strokeStyle = TOK.ink; g.stroke();
    g.strokeStyle = TOK.forest; g.lineWidth = lw * .8;
    for (const y of [-.14, .14]) { g.beginPath(); g.moveTo(-a.w * .34, y * a.h); g.lineTo(a.w * .16, y * a.h); g.stroke(); }
    g.beginPath(); g.moveTo(a.w * .3, -a.h / 2); g.lineTo(a.w * .3, a.h / 2); g.setLineDash([lw * 1.2, lw * 1.6]); g.stroke();
    g.restore();
  }
  // a prop of another owner's, placed by A: the page's callback opts[name](g, A); else that owner's own piece if its
  // file is loaded (looked up now, never at load time); else the plain stand-in. opts[name] === false draws nothing.
  function drawProp(g, o, name, A, lw, plain) {
    const f = o[name]; let r = null;
    if (f === false) return null;
    g.save();
    if (typeof f === 'function') r = f(g, A);
    else if (typeof K[name] === 'function') r = name === 'camera' ? K.camera(g, { x: A.x, y: A.y, w: A.w, h: A.h, dir: A.dir }, Object.assign({ lw, rot: A.rot }, o.cameraOpts)) : K[name](g, A.x, A.y, A.s, Object.assign({ rot: A.rot }, o[name + 'Opts']));
    else plain(g, A, lw);
    g.restore(); return r || null;
  }
  function cameraFallback(g, a, lw) {
    g.save(); g.translate(a.x, a.y); g.rotate(a.rot || 0); g.lineJoin = 'round'; g.lineWidth = lw; g.strokeStyle = TOK.ink;
    g.beginPath(); g.roundRect(-a.w * .22, -a.h * .68, a.w * .26, a.h * .24, a.h * .05); g.fillStyle = TOK.soft; g.fill(); g.stroke();
    g.beginPath(); g.roundRect(-a.w / 2, -a.h / 2, a.w, a.h, a.h * .12); g.fillStyle = TOK.soft; g.fill(); g.stroke();
    g.beginPath(); g.arc(a.w * .06, 0, a.h * .32, 0, TAU); g.fillStyle = TOK.paper; g.fill(); g.stroke();
    g.beginPath(); g.arc(a.w * .06, 0, a.h * .15, 0, TAU); g.fillStyle = TOK.ink; g.fill();
    g.restore();
  }
  // fingertips over one long edge of the phone and the thumb from the other (ws = +1: the fingers wrap its right edge).
  // aim (page px [x, y], optional): the point the thumb presses (a phone anchor): at press 1 the tip is exactly on it,
  // on the way down it comes from its hover place towards it.
  function gripFront(g, lw, skin, a, c, ws, press, H, aim) {
    g.save(); g.translate(c[0], c[1]); g.rotate(a.rot);
    const w = a.w, h = a.h, r = H * .078, caps = [];
    for (let i = 0; i < 3; i++) { const y = h * (-.02 + i * .125); caps.push(capsule([ws * (w * .5 + r * .5), y], [ws * (w * .5 - r * 1.6), y - r * .2], r, r * .92)); }
    skinCaps(g, lw, skin, caps);
    let tip = null;
    if (press != null) {
      const b = [-ws * (w * .5 + r * .7), h * .25];
      tip = [-ws * w * (.16 - .22 * press), h * (.07 - .03 * press)];
      if (aim) {
        // the aim is in the caller's px; this frame is the caller's, translated to c and turned by rot
        const dx = aim[0] - c[0], dy = aim[1] - c[1], cr = Math.cos(a.rot), sr = Math.sin(a.rot), tl = [dx * cr + dy * sr, -dx * sr + dy * cr];
        const u = clamp(press, 0, 1); tip = [tip[0] + (tl[0] - tip[0]) * u, tip[1] + (tl[1] - tip[1]) * u];
      }
      skinCaps(g, lw, skin, [capsule(b, tip, r * 1.2, r * 1.02)]);
    }
    const M = g.getTransform(); g.restore();
    if (!tip) return null;
    const q = g.getTransform().inverse().multiply(M).transformPoint(new DOMPoint(tip[0], tip[1]));
    return [q.x, q.y];
  }

  // ------------------------------------------------------------------ the figure
  // POPP.ep02.figure(g, 'nora28' | 'nora12' | 'nora10', opts): the shared rig draws the body in three layers (the arm
  // behind, the body, the arms in front); her head, the uniform's collar and button, the stripes, her bare feet and
  // what she holds are drawn between and over them. See the header for opts and the info it returns.
  function figureNora(g, spec0, o) {
    o = o || {};
    const ch = specFor(spec0, o);
    const pose = o.pose && POPP._POSES[o.pose] ? o.pose : (o.wear === 'day' && spec0.standDay) || spec0.stand;
    const def = POPP._POSES[pose], n = def.keys.length;
    const i = o.drawing != null ? ((o.drawing % n) + n) % n : o.t != null ? POPP.drawingAt(pose, o.t, o.offset).drawing : (def.hero || 0);
    const p0 = def.keys[i];
    const st = faceState(ch, p0, o);
    let mod = singMod(p0, o);
    if (o.mod) mod = merge(mod || {}, o.mod);
    const p = mod ? merge(p0, mod) : p0;
    const chT = tenseTop(ch, p);   // the rig draws her body from this (the sleeve cap slims in a raised shoulder)
    const scale = o.scale == null ? 1 : o.scale, lw = o.lw || 2.6 * Math.pow(scale, .6);
    const M0 = g.getTransform(), k0 = Math.sqrt(Math.abs(M0.a * M0.d - M0.b * M0.c)) || 1, lwPx = lw * k0;
    const base = Object.assign({}, o, { pose, drawing: i, mod: mod || undefined, expr: 'neutral', lw });
    let facing = o.facing != null ? (o.facing < 0 ? -1 : 1) : isObj(o.seat) && o.seat.facing < 0 ? -1 : 1;
    if (!p.seat && isObj(o.seat)) {   // a pose of hers that leaves a seat or comes to it: she stands where her seated feet are
      if (o.x == null) base.x = o.seat.x + .06 * ch.leg * scale * facing;
      if (o.y == null) base.y = o.seat.floor != null ? o.seat.floor : o.seat.y + (ch.leg * .48 + ch.ankle - ch.legW.thigh * .5) * scale;
      base.facing = facing; delete base.seat;
    } else if (!p.seat && o.facing == null) facing = 1;
    // what the hands hold: the page's own hold functions run once, in their arm's layer; hers are caught and drawn here
    let pass = '';
    const once = s => { const f = o['hold' + s]; return typeof f !== 'function' ? f : (gg, a) => ((p['a' + s] || {}).z === 'back' ? 'back' : 'arms') === pass ? f(gg, a) : undefined; };
    if (o.holdF !== undefined) base.holdF = once('F');
    if (o.holdB !== undefined) base.holdB = once('B');
    const holds = Array.isArray(p.nx) ? p.nx : p.nx ? [p.nx] : [], cap = {}, got = {};
    for (const hd of holds) { const s = hd.side || 'F'; base['hold' + s] = (gg, a) => { cap[s] = a; }; }
    function drawHold(hd) {
      const s = hd.side || 'F', a = cap[s]; if (!a) return;
      const d = [Math.cos(a.angle), Math.sin(a.angle)], nn = facing > 0 ? [d[1], -d[0]] : [-d[1], d[0]], H = a.H, at = hd.at || [0, 0], ks = scale / E.SCALE.adult;
      let c = [a.fist[0] + (d[0] * at[0] + nn[0] * at[1]) * H, a.fist[1] + (d[1] * at[0] + nn[1] * at[1]) * H];
      let rr = hd.rel ? a.angle + (facing < 0 ? Math.PI : 0) + facing * (hd.rot || 0) * D2R : facing * (hd.rot || 0) * D2R;
      if (hd.item === 'phone') {
        let sp = ks * .9 * (o.phoneScale || 1);
        const ap = hd.snap ? o['aim' + s] : null;   // taken from / put on the set's phone place: its centre (and its rot and s)
        if (ap) { const q = Array.isArray(ap) ? { x: ap[0], y: ap[1] } : ap; c = [q.x, q.y]; if (q.rot != null) rr = q.rot; else if (o.phoneRot != null) rr = o.phoneRot; if (q.s) sp = q.s; }
        const w = 50 * sp, h = 100 * sp;
        const A = { x: c[0], y: c[1], s: sp, rot: rr, w, h, on: 'hand', bottom: { x: c[0] - Math.sin(rr) * h / 2, y: c[1] + Math.cos(rr) * h / 2 } };
        const pa = drawProp(g, o, 'phone', A, lw, phoneFallback);
        const ws = (d[0] * Math.cos(rr) + d[1] * Math.sin(rr)) >= 0 ? 1 : -1;
        // what her thumb presses: opts.thumbTo (a name of the phone's anchors, or a page point), else phoneOpts.press
        const tt = o.thumbTo != null ? o.thumbTo : o.phoneOpts && typeof o.phoneOpts.press === 'string' ? o.phoneOpts.press : null;
        const tq = typeof tt === 'string' ? (pa ? pa[tt === 'delete' ? 'del' : tt] : null) : tt;
        const aim = tq && (Array.isArray(tq) ? [tq[0], tq[1]] : tq.x != null ? [tq.x, tq.y] : null);
        const tip = hd.grip === 0 ? null : gripFront(g, lw, ch.skin, A, c, ws, hd.thumb == null ? null : hd.thumb, H, aim);
        got.phone = Object.assign([A.x, A.y], A); if (tip) got.thumb = tip;
      } else if (hd.item === 'ticket') {
        if (hd.take && o.ticketRot != null) rr = o.ticketRot;   // as the machine holds it out
        const sp = ks * TICKET_S * (o.ticketScale || 1), w = 400 * sp, h = 200 * sp, ux = [Math.cos(rr) * facing, Math.sin(rr) * facing];
        // held by its near end: the ticket runs on from her fist, along its own length
        c = [a.fist[0] + ux[0] * (w / 2 - .1 * H) + nn[0] * at[1] * H, a.fist[1] + ux[1] * (w / 2 - .1 * H) + nn[1] * at[1] * H];
        const A = { x: c[0], y: c[1], rot: rr, s: sp, w, h }, ret = drawProp(g, o, 'ticket', A, lw, ticketFallback);
        if (hd.thumb !== 0) {   // her thumb over the print (the ticket's own `print` anchor when its drawing returns one)
          const pr = ret && ret.print && ret.print.x != null ? [ret.print.x, ret.print.y] : c;
          const r = H * .085, b = [a.fist[0] + nn[0] * H * .16, a.fist[1] + nn[1] * H * .16], tp = [pr[0] + (a.fist[0] - pr[0]) * .2, pr[1] + (a.fist[1] - pr[1]) * .2 - h * .03];
          g.save(); skinCaps(g, lw, ch.skin, [capsule(b, tp, r * 1.15, r)]); g.restore(); got.thumb = tp;
        }
        got.ticket = Object.assign([A.x, A.y], A);
      } else if (hd.item === 'camera') {
        const sp = ks * CAMERA_S * (o.cameraScale || 1), w = 240 * sp, h = 152 * sp, A = { x: c[0], y: c[1], w, h, dir: facing, rot: rr, s: sp };
        drawProp(g, o, 'camera', A, lw, cameraFallback);
        g.save(); g.translate(c[0], c[1]); g.rotate(rr);
        const r = H * .078, caps = [];
        for (const sx of [-1, 1]) for (let j = 0; j < 3; j++) { const y = h * (-.2 + j * .2); caps.push(capsule([sx * (w * .5 + r * .5), y], [sx * (w * .5 - r * 1.5), y], r, r * .92)); }
        skinCaps(g, lw, ch.skin, caps); g.restore();
        got.camera = Object.assign([A.x, A.y], A);
      }
    }
    const backHold = hd => hd.z === 'under' || (p['a' + (hd.side || 'F')] || {}).z === 'back';
    // 1: the arm behind (and, from a profile head, the head's frame for this drawing)
    pass = 'back';
    const i0 = POPP.figure(g, chT, Object.assign({}, base, { layer: 'back', look: 0 }));
    for (const hd of holds) if (backHold(hd)) drawHold(hd);
    const P0 = i0.head, d1 = sub(i0.face, P0), d2 = sub(i0.mouth, P0), det = .085;
    const U = [(.87 * d1[0] - .55 * d2[0]) / det, (.87 * d1[1] - .55 * d2[1]) / det], V = [(.3 * d2[0] - .32 * d1[0]) / det, (.3 * d2[1] - .32 * d1[1]) / det];
    const hd0 = p.head || {}, hA = (p.lean || 0) + (p.bend || 0) + (hd0.tilt || 0), h = ch.head;
    const Mh0 = new DOMMatrix([U[0], U[1], V[0], V[1], P0[0] + 1.05 * V[0], P0[1] + 1.05 * V[1]]);
    const view = o.view || p.view || null;
    const hv = view === 'back' ? 'back' : (o.look != null ? (+o.look || 0) : view === 'front' ? 1 : (hd0.front || 0)) > .5 ? 'front' : 'profile';
    const Mh = hv === 'front' ? Mh0.rotate(-.4 * hA).translate(-.02, 0) : hv === 'back' ? Mh0.rotate(-.4 * hA) : hd0.flip ? Mh0.rotate(-2 * (hd0.tilt || 0)).translate(-(hd0.fx || 0), 0).scale(-1, 1) : Mh0;
    const Mt = new DOMMatrix([U[0] / h, U[1] / h, V[0] / h, V[1] / h, i0.hip[0], i0.hip[1]]).rotate(-hA);
    // 2: the body (the rig is given a head of no size: hers is drawn here), then what is hers on it
    pass = 'body';
    const info = POPP.figure(g, Object.assign({}, chT, { head: .02 }), Object.assign({}, base, { layer: 'body' }));
    let button = null, bt = null;
    if (ch.barefoot && !view) bareFeet(g, Mt, lwPx, ch, p, info);
    if (ch.uniform && view !== 'back') { bt = inFrame(g, Mt, lwPx, pen => uniform(pen, ch, p)); button = { c: mpt(Mt, bt.c), r: bt.r * Math.hypot(Mt.a, Mt.b) }; }
    if (ch.stripes && view !== 'back') inFrame(g, Mt, lwPx, pen => stripes(pen, ch, p));
    inFrame(g, Mh, lwPx, pen => hv === 'front' ? headFront(pen, ch, st, o.eyePair) : hv === 'back' ? headBack(pen) : headProfile(pen, ch, st));
    // 3: the arms in front, then what they hold
    pass = 'arms';
    POPP.figure(g, chT, Object.assign({}, base, { layer: 'arms' }));
    // the red button again, over the sleeves: at twelve it is always a whole disc (row 1 cuts from the record light to it)
    if (bt) inFrame(g, Mt, lwPx, pen => pen.shape([circ(bt.c[0], bt.c[1], bt.r)], TOK.rec, .45));
    for (const hd of holds) if (!backHold(hd)) drawHold(hd);
    // info: the rig's (page px, each point an [x, y] array that also has .x and .y), plus hers
    const inv = M0.inverse(), out = {};
    const pt = q => { const r = inv.transformPoint(new DOMPoint(q[0], q[1])), a = [r.x, r.y]; a.x = r.x; a.y = r.y; return a; };
    const pg = q => { const a = [q[0], q[1]]; a.x = q[0]; a.y = q[1]; return a; };
    for (const k in info) { const v = info[k]; out[k] = Array.isArray(v) && v.length === 2 && typeof v[0] === 'number' ? pt(v) : v; }
    for (const k of ['head', 'face']) out[k] = pt(i0[k]);
    out.mouth = pt(mpt(Mh, hv === 'front' ? MCF : MC));
    const F = FACE[ch.age];
    out.eye = pt(mpt(Mh, hv === 'front' ? [0, F.front.ey] : [F.eye[0], F.eye[1]]));
    out.top = out.head[1]; out.pose = pose; out.headView = hv; out.facing = facing;
    out.headH = Math.hypot(V[0], V[1]) / k0;
    const sh = shouldersOf(ch, p); out.shoulderB = pt(mpt(Mt, sh.B)); out.shoulderF = pt(mpt(Mt, sh.F));
    if (button) { out.button = pt(button.c); out.button.r = button.r / k0; }
    for (const k in got) { out[k] = got[k]; if (out[k].x == null) { out[k].x = out[k][0]; out[k].y = out[k][1]; } }
    if (def.step) out.next = pg([(base.x != null ? base.x : o.x || 0) + def.step * ch.leg * scale * facing, base.y != null ? base.y : o.y || 0]);
    return out;
  }
  // a raised shoulder (review fix): as the shrug rises past .16 the sleeve's ease comes in, to .58 of it at .3 and up,
  // so the sleeve's cap tucks under her jaw instead of swelling up beside it into a block that swallows the chin. The
  // sung breath (+.16 on a level key) is untouched.
  function tenseTop(ch, p) {
    const k = clamp(((p.shrug || 0) - .16) / .14, 0, 1);
    if (!k || !ch.top || ch.top.sleeveEase == null) return ch;
    return Object.assign({}, ch, { top: Object.assign({}, ch.top, { sleeveEase: ch.top.sleeveEase * (1 - .42 * k) }) });
  }
  // the body sings too: the chest lifts on the breath, the head tips a little on the long notes
  function singMod(p, o) {
    const s = o.sing != null ? o.sing : p.sing;
    if (s == null || s === 'rest' || s === 'smile') return null;
    const ht = (p.head || {}).tilt || 0, tst = p.tst || 1;
    if (s === 'breath') return { tst: tst * 1.035, shrug: (p.shrug || 0) + .16, head: { tilt: ht - 5 } };
    const long = s === 2 || s === 5 || s === 6;
    return { tst: tst * (long ? 1.015 : 1.006), head: { tilt: ht - (long ? 6 : s === 3 ? 3 : s === 1 ? -1 : 1) } };
  }

  E.addCast('nora28', N28, figureNora);
  E.addCast('nora12', N12, figureNora);
  E.addCast('nora10', N10, figureNora);

  // ------------------------------------------------------------------ poses
  // Keys are the shared rig's (root and feet in leg lengths, hands in arm lengths from the shoulder), plus hers:
  // eyes (a GAZE name or an eye kind), mouth, and nx = what a hand holds ({item, side, at [along, across] in hand
  // sizes from the fist, rot deg (0 = upright, + = leaning the way she faces), thumb 0-1, z: 'under'}).
  const breathe = (k, x2) => [X(k, { fr: 12 }), X(k, X({ root: [k.root[0], k.root[1] - (k.seat ? 0 : .003)], tst: (k.tst || 1) * 1.012, fr: 12 }, x2 || {}))];

  // ---- standing. Guarded, not stiff: the far arm hangs in front of her and the near hand holds its wrist.
  const ST = { turn: .3, root: [0, -.985], lean: 0, ptilt: 2, tilt: -1, tuck: .6, head: { tilt: 5, dx: .02 }, expr: 'neutral',
    lB: lg(-.10, 0, -2), lF: lg(.09, 0, 3),
    aB: am(.15, .90, 'relax', -1, 6, 'front'), aF: am(-.065, .715, 'grip', -1, 38, 'front') };
  // twelve, at the front of the class: hands clasped in front of her, feet together
  const C12 = X(ST, { turn: .15, tuck: .3, head: { tilt: 3, dx: .02 }, lB: lg(-.07, 0, -3), lF: lg(.07, 0, 3),
    aF: am(-.10, .80, 'fist', -1, 24, 'front'), aB: am(.19, .79, 'fist', 1, -4, 'front') });
  const S10 = X(ST, { head: { tilt: 8, dx: .03 }, lean: 1, lB: lg(-.09, 0, -2), lF: lg(.10, 0, 4), aB: am(-.05, .95, 'relax', -1, 2, 'back'), aF: am(.0, .95, 'relax', -1, 2) });
  // head and shoulders for the close-up: the same key at every age, so the heads sit alike
  const BUST = X(ST, { turn: .15, tuck: .3, head: { tilt: 2, dx: .02 }, aB: am(-.05, .95, 'relax', -1, 2, 'back'), aF: am(.0, .95, 'relax', -1, 2) });

  // ---- seated on the bedroom chair (opts.seat = the set's chair anchor), facing the phone on its stand
  const CH = { seat: 1, turn: .32, root: [-.06, 0], legs: 'FB', lean: 3, tilt: 0, tuck: .5, expr: 'neutral', eyes: 'ahead',
    lF: lg(.33, 0, -3, 1), lB: lg(.43, 0, 5, 1, { r: .7 }), head: { tilt: 6, dx: .02 },
    aF: am(0, 0, 'relax', -1, 14, 'front', { kn: 'F', ko: [-1.05, -.42] }),
    aB: am(0, 0, 'relax', -1, 14, 'back', { kn: 'B', ko: [-.8, -.42] }) };
  // she sits up to sing: the back straight, the chin level, both hands on her knees
  const CS = X(CH, { lean: 0, tst: 1.012, head: { tilt: 1 }, aF: { ko: [-.55, -.46] }, aB: { ko: [-.4, -.46] } });
  // the phone in her hand (the screen is turned to us, as the set's is on its stand): tense, the head down to it
  const PH = { item: 'phone', side: 'F', at: [.34, .52], rot: -8, thumb: 0 };
  // a raised shoulder keeps her neck: the rig sinks the neck by shrug x .5, so a tense key gives it back (head.nl), and
  // the figure slims the sleeve cap as the shrug rises (see tenseTop), so the chin and the neck still read above it
  const NK = s => 1 / (1 - s * .5);
  // (review fix: shrug .3, was .54; the near shoulder no longer lifted on its own (aF up 0, was .08); the neck given back.
  // The sweater swelled into a block that swallowed her chin.)
  const CP = X(CH, { lean: 4, shrug: .3, tst: 1.02, head: { tilt: 12, dx: .06, nl: NK(.3) }, expr: 'worry', eyes: 'phone',
    aF: am(.37, .50, 'fist', -1, -52, 'front', { hs: 'fist', up: 0 }), aB: { up: .08 }, nx: PH });
  // after the delete: the shoulders down, the back let go, the phone lowered to her lap (shrug -.5, was -.38, so the
  // drop from CP stays about 36 px at the master: the two inches)
  const CD = X(CP, { lean: 5, bend: 4, shrug: -.5, tst: .978, head: { tilt: 14, dx: .04, nl: 1 }, expr: 'calm', eyes: 'phone',
    aF: am(.34, .60, 'fist', -1, -44, 'front', { hs: 'fist', up: -.28 }), aB: { up: -.28 }, nx: X(PH, { rot: -22, thumb: .2 }) });
  // a hand out to something offered (opts.aimF = the page point; with none it reaches ahead of her)
  const REACH = (x, y, s, ao, x2) => am(x, y, s, -1, -14, 'front', Object.assign({ at: 'aim', ao: ao || [0, 0], lead: .35 }, x2));
  const TK = { item: 'ticket', side: 'F', at: [0, .04], rot: 0 };
  // the phone taken from, or put on, the set's phone place (opts.aimF = anchors.standPhone / pillowPhone): her fist
  // behind its lower half, the hand at angle ra
  const TAKE = (x, y, ao, ra) => REACH(x, y, 'fist', ao, { hs: 'fist', ra });
  const SNAP = X(PH, { thumb: .3, snap: 1 });

  // ---- on the bed by her pillow (opts.seat = the set's bedSeat anchor, which faces the pillow): turned to the phone
  const BD = X(CH, { turn: .34, lean: 7, bend: 5, head: { tilt: 20, dx: .05 }, eyes: 'phone', expr: 'neutral',
    lF: lg(.28, 0, -3, 1), lB: lg(.38, 0, 5, 1, { r: .7 }), aF: { ko: [-.95, -.42] }, aB: { ko: [-.7, -.42] } });
  const BS = X(BD, { lean: 5, bend: 3, tst: 1.012, head: { tilt: 16 }, aF: { ko: [-.5, -.46] }, aB: { ko: [-.36, -.46] } });
  const BTAP = (ao, x2) => X(BD, X({ lean: 15, bend: 7, head: { tilt: 21, dx: .06 }, aF: REACH(.72, .46, 'point', ao, { r: 8 }) }, x2 || {}));

  // ---- the phone carried from the stand to the pillow: up from the chair, the phone taken, the walk, the phone set down
  const RISE = { turn: .32, root: [-.02, -.60], lean: 24, tuck: .4, head: { tilt: -10, dx: .03 }, expr: 'neutral', eyes: 'ahead',
    lF: lg(.33, 0, -3, 1), lB: lg(.43, 0, 5, 1), aF: am(.20, .66, 'relax', -1, 10), aB: am(.16, .68, 'relax', -1, 10, 'back') };
  const UP = { turn: .34, root: [.38, -.985], lean: 1, ptilt: 2, tuck: .5, head: { tilt: 4, dx: .02 }, expr: 'neutral', eyes: 'ahead',
    lF: lg(.33, 0, -2), lB: lg(.43, 0, 4), aF: am(.02, .94, 'relax', -1, 2), aB: am(-.04, .94, 'relax', -1, 2, 'back') };
  const PHC = { item: 'phone', side: 'F', at: [.30, .50], rot: -4, thumb: .2 };   // carried upright against her chest
  const CARRY = { aF: am(.26, .47, 'fist', -1, -62, 'front', { hs: 'fist' }), aB: am(-.06, .93, 'relax', -1, 4, 'back'), nx: PHC };
  const WALK = X({ turn: .5, lean: 3, tuck: .4, head: { tilt: 3, dx: .02 }, expr: 'neutral', eyes: 'ahead' }, CARRY);
  const W0 = X(WALK, { root: [0, -.962], lF: lg(.145, 0, -9), lB: lg(-.145, -.012, 16), aB: { h: [.07, .92] } });
  const W1 = X(WALK, { root: [0, -.985], lF: lg(0, 0, 0), lB: lg(.03, -.075, 22, 1), aB: { h: [0, .94] } });
  const W2 = X(WALK, { root: [0, -.962], lB: lg(.145, 0, -9), lF: lg(-.145, -.012, 16), aB: { h: [-.09, .92] } });
  const W3 = X(WALK, { root: [0, -.985], lB: lg(0, 0, 0), lF: lg(.03, -.075, 22, 1), aB: { h: [0, .94] } });

  // ---- daytime, standing (wear: 'day')
  const DAY = X(ST, { expr: 'polite', head: { tilt: 4, dx: .02 } });
  const CAM = { item: 'camera', side: 'F', at: [.52, .30], rot: 0 };
  const CAMH = (y, x2) => X(DAY, X({ aF: am(.27, y, 'fist', -1, -70, 'front', { hs: 'fist' }), aB: am(.47, y + .015, 'fist', -1, -70, 'front'), nx: CAM }, x2 || {}));

  E.addPoses({
    e2_n28_stand: { loop: true, keys: breathe(ST) },
    e2_n12_stand: { loop: true, keys: breathe(C12) },
    e2_n10_stand: { loop: true, keys: breathe(S10) },
    e2_n_bust: { loop: true, keys: breathe(BUST) },

    // the chair
    e2_n28_chair: { loop: true, keys: breathe(CH) },
    e2_n28_chair_sing: { loop: true, keys: [X(CS, { fr: 6 }), X(CS, { head: { tilt: -1 }, tst: 1.02, fr: 6 })] },
    // the laugh lands: 0 the note cut off on "me", 1 her eyes go to the room behind her, 2 the mouth shuts, 3 held
    e2_n28_chair_laugh: { loop: false, hero: 1, keys: [
      X(CS, { shrug: .26, tst: 1.035, head: { tilt: -4, nl: NK(.26) }, expr: 'startle', fr: 2 }),
      X(CS, { shrug: .32, tst: 1.025, head: { tilt: -2, nl: NK(.32) }, expr: 'startle', eyes: 'back', fr: 5 }),
      X(CS, { shrug: .36, tst: 1.02, lean: -1, head: { tilt: -7, dx: -.01, nl: NK(.36) }, expr: 'hurt', fr: 4 }),
      X(CS, { shrug: .36, tst: 1.02, lean: 0, head: { tilt: -5, nl: NK(.36) }, expr: 'hurt', fr: 12 })] },
    // the phone off its stand and into her hand: 0 she leans and takes it (opts.aimF = the set's stand anchor: the phone
    // is drawn standing on that point), 1 half-way in, 2 held. _put is the same back again.
    e2_n28_chair_take: { loop: false, hero: 2, keys: [
      X(CH, { lean: 19, bend: 5, head: { tilt: -3, dx: .04 }, aF: TAKE(.92, -.06, [-.10, .65], -80), nx: SNAP, fr: 3 }),
      X(CH, { lean: 10, shrug: .3, head: { tilt: 8, dx: .04, nl: NK(.3) }, aF: am(.62, .28, 'fist', -1, -60, 'front', { hs: 'fist' }), nx: X(PH, { rot: -4 }), fr: 3 }),
      X(CP, { fr: 6 })] },
    e2_n28_chair_put: { loop: false, hero: 2, keys: [
      X(CH, { lean: 10, shrug: .1, head: { tilt: 6, dx: .04 }, aF: am(.62, .28, 'fist', -1, -60, 'front', { hs: 'fist' }), nx: X(PH, { rot: -4 }), fr: 3 }),
      X(CH, { lean: 19, bend: 5, head: { tilt: -3, dx: .04 }, aF: TAKE(.92, -.06, [-.10, .65], -80), nx: SNAP, fr: 3 }),
      X(CH, { fr: 6 })] },
    // holding the phone, her thumb hovering: the "before" of row 10 (shoulders up by her ears)
    e2_n28_chair_phone: { loop: true, keys: breathe(CP) },
    // the tap: 0 the thumb comes down, 1 pressed, 2 off again
    e2_n28_chair_tap: { loop: false, hero: 1, keys: [
      X(CP, { head: { tilt: 19 }, aF: { h: [.37, .508] }, nx: X(PH, { thumb: .7 }), fr: 1 }),
      X(CP, { head: { tilt: 20 }, aF: { h: [.37, .515] }, nx: X(PH, { thumb: 1 }), fr: 3 }),
      X(CP, { nx: X(PH, { thumb: .15 }), fr: 4 })] },
    // her shoulders drop a good two inches: 0 before (= _chair_phone), 1 going, 2 past it, 3 settled (= _chair_low)
    e2_n28_chair_drop: { loop: false, hero: 3, keys: [
      X(CP, { fr: 2 }),
      X(CP, { lean: 5, bend: 2, shrug: .15, tst: 1.0, head: { tilt: 16, nl: NK(.15) }, expr: 'calm', eyes: 'closed', mouth: 'breath', aF: am(.36, .55, 'fist', -1, -48, 'front', { hs: 'fist', up: -.05 }), aB: { up: -.05 }, nx: X(PH, { rot: -16, thumb: .2 }), fr: 2 }),
      X(CD, { lean: 6, bend: 6, shrug: -.6, tst: .966, head: { tilt: 19, dx: .05 }, eyes: 'closed', mouth: 'breath', aF: { h: [.34, .615], up: -.38 }, aB: { up: -.38 }, fr: 3 }),
      X(CD, { fr: 12 })] },
    e2_n28_chair_low: { loop: true, keys: breathe(CD) },
    // the offered ticket (opts.aimF = the grip of the machine's arm): 0 she looks up at it, 1 her hand goes out,
    // 2 she has it, her thumb over the print, 3 held in front of her, looked at
    e2_n28_chair_ticket: { loop: false, hero: 3, keys: [
      X(CH, { lean: 2, head: { tilt: -3 }, eyes: 'ahead', fr: 4 }),
      X(CH, { root: [-.02, 0], lean: 17, bend: 4, head: { tilt: -4, dx: .03 }, aF: REACH(.84, -.20, 'palm', [-1.25, .34], { ra: -34 }), fr: 3 }),
      X(CH, { root: [.03, 0], lean: 23, bend: 6, head: { tilt: -5, dx: .03 }, aF: REACH(.86, -.22, 'fist', [-.16, .12], { hs: 'fist', ra: -22, st: .04 }), nx: X(TK, { rot: 8, take: 1 }), fr: 4 }),
      X(CH, { lean: 4, head: { tilt: 15, dx: .04 }, eyes: 'down', aF: am(.36, .47, 'fist', -1, 0, 'front', { hs: 'fist', ra: -14 }), nx: X(TK, { rot: -14 }), fr: 12 })] },
    // pocketed without a look: her eyes stay on the phone. 0 the hand comes back with it, 1 half in, 2 in, 3 hand home
    e2_n28_chair_pocket: { loop: false, hero: 3, keys: [
      X(CH, { aF: am(.20, .58, 'fist', -1, 0, 'front', { hs: 'fist', ra: 24 }), nx: X(TK, { rot: 24 }), fr: 3 }),
      X(CH, { aF: am(.05, .64, 'fist', -1, 0, 'front', { hs: 'fist', ra: 66 }), nx: X(TK, { rot: 66, at: [0, 0], z: 'under', thumb: 0 }), fr: 3 }),
      X(CH, { aF: am(.035, .665, 'pocket', -1, 0, 'front'), fr: 4 }),
      X(CH, { fr: 12 })] },
    // her hand, shaking: two drawings that alternate, the hand out towards the phone (opts.aimF optional)
    e2_n28_chair_shake: { loop: true, keys: [
      X(CH, { lean: 8, head: { tilt: 9, dx: .03 }, expr: 'worry', aF: REACH(.60, .16, 'relax', [-1.1, -.1], { ra: 4 }), fr: 1 }),
      X(CH, { lean: 8, head: { tilt: 9, dx: .03 }, expr: 'worry', aF: REACH(.60, .16, 'relax', [-1.02, -.02], { ra: 10 }), fr: 1 })] },

    // the phone to the pillow
    // up from the chair (opts.seat = the chair anchor, as for the seated poses): 0 forward, 1 half up, 2 standing
    e2_n28_rise: { loop: false, hero: 2, step: .38, keys: [
      X(RISE, { fr: 3 }),
      X(RISE, { root: [.14, -.82], lean: 13, head: { tilt: -4, dx: .03 }, aF: am(.10, .86, 'relax', -1, 6), aB: am(.06, .88, 'relax', -1, 6, 'back'), fr: 3 }),
      X(UP, { fr: 6 })] },
    // standing, she takes the phone from its stand (opts.aimF = the stand anchor): 0 the reach, 1 it is hers
    e2_n28_fetch: { loop: false, hero: 1, keys: [
      X(UP, { root: [0, -.98], lean: 9, lF: lg(.10, 0, 3), lB: lg(-.12, 0, -3), head: { tilt: 2, dx: .04 }, aF: TAKE(.80, .10, [-.10, .65], -80), nx: SNAP, fr: 4 }),
      X(UP, X({ root: [0, -.985], lF: lg(.10, 0, 3), lB: lg(-.12, 0, -3), head: { tilt: 8, dx: .03 }, eyes: 'phone', fr: 6 }, CARRY))] },
    // the walk with it, four drawings to two steps; she advances .145 leg x scale a drawing (info.next)
    e2_n28_carry: { loop: true, hold: 2, step: .145, keys: [W0, W1, W2, W3] },
    // by the bed (stand her at the set's marks.byBed, facing the pillow): 0 she bends and sets the phone on the pillow
    // (opts.aimF = the set's pillowPhone anchor, opts.phoneRot its rot), 1 her hand comes away
    e2_n28_bed_place: { loop: false, hero: 1, keys: [
      X(UP, { root: [0, -.95], lean: 22, bend: 9, lF: lg(.12, 0, 3), lB: lg(-.14, 0, -3), head: { tilt: 0, dx: .06 }, eyes: 'phone',
        aF: TAKE(.80, .40, [-.52, .07], 25), aB: am(.10, .92, 'relax', -1, 4, 'back'), nx: X(SNAP, { rot: -17, thumb: .2 }), fr: 4 }),
      X(UP, { root: [0, -.965], lean: 12, bend: 4, lF: lg(.12, 0, 3), lB: lg(-.14, 0, -3), head: { tilt: 10, dx: .04 }, eyes: 'phone', aF: am(.22, .66, 'relax', -1, 8), aB: am(.04, .93, 'relax', -1, 4, 'back'), fr: 6 })] },
    // she sits on the bed beside it (opts.seat = the set's bedSeat): 0 coming down, 1 seated
    e2_n28_bed_sit: { loop: false, hero: 1, keys: [
      X(BD, { root: [-.06, -.09], lean: 16, bend: 4, head: { tilt: 8, dx: .05 }, aF: { ko: [-.5, -.5] }, fr: 3 }),
      X(BD, { tst: .975, fr: 6 })] },
    e2_n28_bed: { loop: true, keys: breathe(BD) },
    e2_n28_bed_sing: { loop: true, keys: [X(BS, { fr: 6 }), X(BS, { head: { tilt: 14 }, tst: 1.02, fr: 6 })] },
    // on "me" the laugh comes back: 0 her eyes flick to the room, 1 they come back, 2 she is singing still. The page
    // keeps passing sing: the mouth never stops.
    e2_n28_bed_flinch: { loop: false, hero: 0, keys: [
      X(BS, { shrug: .34, head: { tilt: 9, nl: NK(.34) }, eyes: 'back', fr: 3 }),
      X(BS, { shrug: .24, head: { tilt: 13, nl: NK(.24) }, eyes: 'down', fr: 2 }),
      X(BS, { shrug: .12, head: { nl: NK(.12) }, fr: 6 })] },
    // a finger to the phone on the pillow (opts.aimF = the point on its screen: stop, or SEND): 0 over it, 1 pressed, 2 away
    e2_n28_bed_tap: { loop: false, hero: 1, keys: [
      BTAP([-1.04, -.14], { fr: 3 }), BTAP([-.93, -.03], { lean: 16, fr: 3 }),
      X(BD, { lean: 10, bend: 6, aF: am(.36, .60, 'relax', -1, 4), fr: 6 })] },
    // her hand, shaking, half-way to the phone (opts.aimF optional)
    e2_n28_bed_shake: { loop: true, keys: [
      BTAP([-1.75, -.42], { lean: 11, expr: 'worry', aF: { s: 'relax', ra: 14 }, fr: 1 }),
      BTAP([-1.67, -.34], { lean: 11, expr: 'worry', aF: { s: 'relax', ra: 20 }, fr: 1 })] },
    // sent. She stays: 0 the hand comes home, 1-2 she breathes, looking at it
    e2_n28_bed_stay: { loop: false, hero: 2, keys: [
      X(BD, { lean: 9, bend: 6, aF: am(.28, .66, 'relax', -1, 8), fr: 4 }),
      X(BD, { shrug: -.15, expr: 'calm', eyes: 'phone', fr: 12 }),
      X(BD, { shrug: -.15, expr: 'calm', eyes: 'phone', tst: 1.012, fr: 12 })] },

    // daytime
    e2_n28_day: { loop: true, keys: breathe(DAY) },
    // one small polite step aside (back, away from what is held out): 0 the weight goes, 1 the step and a little open
    // hand, 2 the feet together again, 3 as she stood. She ends .2 leg x scale behind where she began (info.next).
    e2_n28_aside: { loop: false, hero: 1, step: -.2, keys: [
      X(DAY, { root: [-.03, -.98], lean: -2, head: { tilt: 6, dx: .01 }, eyes: 'down', fr: 2 }),
      X(DAY, { root: [-.10, -.972], lean: -3, lB: lg(-.30, 0, -4), lF: lg(.09, 0, 7), head: { tilt: 6, dx: .0 }, eyes: 'down',
        aF: am(.15, .50, 'palm', -1, -58, 'front'), aB: am(.13, .91, 'relax', -1, 6, 'front'), fr: 3 }),
      X(DAY, { root: [-.20, -.98], lean: -1, lB: lg(-.30, 0, -2), lF: lg(-.11, -.01, 6), head: { tilt: 5 }, aF: am(.10, .62, 'palm', -1, -30, 'front'), fr: 2 }),
      X(DAY, { root: [-.20, -.985], lB: lg(-.30, 0, -2), lF: lg(-.11, 0, 3), fr: 5 })] },
    // the relieved smile: 0 the breath held, 1 let go, 2 the smile
    e2_n28_relief: { loop: false, hero: 2, keys: [
      X(DAY, { shrug: .16, tst: 1.02, expr: 'worry', fr: 3 }),
      X(DAY, { shrug: -.2, tst: .985, lean: 1, head: { tilt: 8 }, expr: 'relief', mouth: 'breath', fr: 3 }),
      X(DAY, { shrug: -.25, tst: .99, lean: 1, head: { tilt: 7 }, expr: 'relief', fr: 12 })] },
    // a hand gives her the camera before she has moved (opts.aimF = where it is held out; the page draws that hand
    // and the camera until drawing 2): 0 she sees it, 1 both hands go out, 2 she has it
    e2_n28_camera_take: { loop: false, hero: 2, keys: [
      X(DAY, { head: { tilt: 0, dx: .02 }, expr: 'neutral', eyes: 'ahead', fr: 4 }),
      X(DAY, { lean: 5, head: { tilt: 2, dx: .03 }, expr: 'neutral', aF: REACH(.62, .30, 'open', [-1.2, .1], { r: -10 }), aB: am(.52, .36, 'open', -1, -20, 'front'), fr: 3 }),
      CAMH(.47, { lean: 2, head: { tilt: 9 }, expr: 'polite', eyes: 'down', fr: 8 })] },
    // she holds it up: 0 lifting, 1 up, the relieved smile
    e2_n28_camera_up: { loop: false, hero: 1, keys: [
      CAMH(.36, { head: { tilt: 5 }, expr: 'smile', fr: 3 }),
      CAMH(.25, { lean: -1, head: { tilt: 1 }, expr: 'relief', fr: 8 })] },
    // the smile, held a beat too long: 0 the smile, 1 the eyes have stopped, 2 they drop; the smile is still there
    e2_n28_camera_smile: { loop: false, hero: 1, keys: [
      CAMH(.25, { lean: -1, head: { tilt: 1 }, expr: 'happy', fr: 8 }),
      CAMH(.25, { lean: -1, head: { tilt: 1 }, expr: 'held', fr: 12 }),
      CAMH(.27, { lean: 0, head: { tilt: 4 }, expr: 'held', eyes: 'down', fr: 12 })] },

    // twelve: the laugh. 0 the note stops on "me", 1 frozen with the mouth still open (the close-up holds this), 2 shut
    e2_n12_freeze: { loop: false, hero: 1, keys: [
      X(C12, { shrug: .06, tst: 1.035, head: { tilt: -3, dx: .02 }, expr: 'startle', fr: 2 }),
      X(C12, { shrug: .1, tst: 1.03, head: { tilt: 5, dx: .02 }, expr: 'startle', eyes: 'down', aF: { h: [-.10, .785] }, aB: { h: [.19, .775] }, fr: 12 }),
      X(C12, { shrug: .12, tst: 1.02, lean: 1, head: { tilt: 13, dx: .03 }, expr: 'hurt', eyes: 'down', aF: { h: [-.10, .78] }, aB: { h: [.19, .77] }, fr: 12 })] }
  });

  // ------------------------------------------------------------------ close-up: her face (row 1 to row 2's match cut)
  // noraFace(g, {age, x, y, scale, sing, expr, look, eyes, blink, lw, at, buttonR}): head and shoulders, placed by the
  // MOUTH: (x, y) is the centre of her mouth and scale 1 makes the head 540 px tall, at 12 and at 28 alike. At 12,
  // at: 'button' places her by the red button instead ((x, y) = its centre) and buttonR (px) sets the scale so the
  // button has that radius (row 1: the record light's centre and r).
  function noraFace(g, o) {
    o = o || {};
    const id = o.age === 12 ? 'nora12' : o.age === 10 ? 'nora10' : 'nora28', ch = E.cast[id];
    let k = o.scale == null ? 1 : o.scale;
    const x = o.x || 0, y = o.y || 0, byButton = o.at === 'button' && ch.uniform;
    const optsAt = kk => { const op = Object.assign({}, o, { pose: o.pose || 'e2_n_bust', scale: kk * 540 / ch.head, facing: o.facing || 1, lw: o.lw || K.LW * 1.8 * kk });
      if (typeof o.look === 'string' || Array.isArray(o.look)) { op.eyes = o.look; delete op.look; }   // look: where her eyes go
      if (o.t == null && o.drawing == null) op.drawing = 0; delete op.at; delete op.buttonR; return op; };
    // where the mouth (or the button) falls for this drawing (a dry pass: nothing is painted), then the figure with it on (x, y)
    const dryAt = kk => { g.save(); g.beginPath(); g.rect(0, 0, 0, 0); g.clip(); const r = figureNora(g, ch, Object.assign(optsAt(kk), { x: 0, y: 0 })); g.restore(); return r; };
    let dry = dryAt(k);
    if (o.buttonR > 0 && dry.button && dry.button.r > 0) { k *= o.buttonR / dry.button.r; dry = dryAt(k); }
    const p = byButton && dry.button ? dry.button : dry.mouth;
    return figureNora(g, ch, Object.assign(optsAt(k), { x: x - p[0], y: y - p[1] }));
  }
  E.add('noraFace', noraFace);

  // ------------------------------------------------------------------ close-up: her hand round the phone (rows 3, 31, 36
  // and the final take). Two layers, so the page draws the phone between them:
  //   const h = noraHand(g, {layer: 'back', x, y, scale, ...}); phone(g, h.phone ...); noraHand(g, {layer: 'front', ...same})
  // (x, y) = the CENTRE of the phone's body, scale = the phone's (50 x 100 px at scale 1, as POPW.ep02.phone takes it;
  // or give w and h in page px). Her right hand: the palm behind the phone, four fingertips over its left edge (on its
  // rim and bezel with tips 'edge', the default; onto the screen with tips 'over'), the thumb in from the right to thumb {x, y}
  // (page px, the tip). press 0 = hovering just above it (towards the screen's top), 1 = on it. shake = px.
  function noraHand(g, o) {
    o = o || {};
    const k = o.scale == null ? 1 : o.scale, w = o.w || 50 * k, h = o.h || 100 * k, hs = o.hand === 'left' ? -1 : 1, press = clamp(o.press || 0, 0, 1);
    const d = o.drawing != null ? o.drawing : o.t != null ? Math.floor(o.t * 12 + 1e-6) : 0, sk = o.shake ? (((d % 2) + 2) % 2 ? 1 : -1) * o.shake : 0;
    const x = (o.x || 0) + sk * .8, y = (o.y || 0) - sk * .55, rot = (o.rot || 0) + sk * .014 * (50 / w);
    const lw = o.lw || K.LW * Math.max(1, Math.pow(w / 50, .55)), skin = SKIN, layer = o.layer || 'all';
    const M = new DOMMatrix().translate(x, y).rotate(rot / D2R).translate(0, h / 2).scale(hs, 1), Mi = M.inverse();
    const loc = q => { const r = Mi.transformPoint(new DOMPoint(q.x != null ? q.x : q[0], q.y != null ? q.y : q[1])); return [r.x, r.y]; };
    const W = (a, b) => [a * w, b * w];   // local: origin = the phone's bottom centre, x to her thumb's side, y down, in phone widths
    // the thumb: from its root on the ball of the hand to the tip; two bones, the knuckle bowed up and out
    const B = W(.70, -.50), l1 = .56 * w, l2 = .50 * w;
    let T = o.thumb ? loc(o.thumb) : W(.05, -.62);
    // hovering: the tip waits straight above its target (towards the screen's top), so what it will press stays in view
    // below it; hover (px) sets the height. Default: half the target's height (a rect's h, a circle's r) plus the pad, so
    // the pad stops at the target's top edge; for a bare point a quarter of a phone button's height (.456 w) plus the pad
    if (press < 1) {
      const tg = o.thumb || {}, half = tg.h > 0 ? tg.h / 2 : tg.r > 0 ? tg.r : .25 * .456 * w, hv = o.hover != null ? o.hover : half + .14 * w;
      T = add(T, [0, -hv * (1 - press)]);
    }
    { const v = sub(T, B), dl = Math.hypot(v[0], v[1]), mx = (l1 + l2) * .985; if (dl > mx) T = add(B, mul(v, mx / dl)); }
    const Kn = ik(B, T, l1, l2, T[0] <= B[0] ? -1 : 1);
    const fy = [-.50, -.76, -1.02, -1.27];   // the four fingers, index highest
    g.save(); g.transform(M.a, M.b, M.c, M.d, M.e, M.f); g.lineJoin = 'round'; g.lineCap = 'round';
    const pen = new Pen(g, lw);
    const held = o.hold !== false;
    if (layer !== 'front' && held) {
      // the forearm, the palm behind the phone (its heel under the bottom edge, the ball of the thumb beside it), the fingers going round
      pen.shape([capsule(W(.50, .06), W(1.45, 2.3), .40 * w, .44 * w)], skin, 1);
      pen.shape([blob([W(-.34, .14), W(.18, .30), W(.70, .22), W(.93, -.14), W(.95, -.52), W(.80, -.86), W(.50, -1.02), W(0, -1.0), W(-.36, -.8), W(-.44, -.3)])], skin, 1);
      pen.shape(fy.map(v => capsule(W(-.2, v), W(-.60, v + .01), .125 * w, .12 * w)), skin, 1);
      pen.line(curve([W(.62, .16), W(.80, -.02), W(.86, -.24)]), .8);   // the crease at the wrist
    }
    if (layer !== 'back') {
      if (held) {   // the fingertips: on the phone's rim and bezel ('edge': nothing on the screen is covered) or onto the screen ('over')
        const tx = o.tips === 'over' ? -.33 : -.58, tp = tx + .33;
        pen.shape(fy.map((v, i) => capsule(W(-.62 + (o.tips === 'over' ? .02 : 0), v + .01), W(tx + (i === 3 ? -.03 : 0), v - .015), .12 * w, .108 * w)), skin, 1);
        for (const v of fy) pen.line(curve([W(-.40 + tp, v - .085), W(-.345 + tp, v - .02), W(-.40 + tp, v + .06)]), .7);   // the nails
      } else {   // the phone lies where it was put: her forearm and her closed hand come in beside it, the thumb over it
        pen.shape([capsule(W(1.12, -.2), W(2.0, 2.1), .40 * w, .44 * w)], skin, 1);
        pen.shape([blob([W(.60, -.08), W(.92, .16), W(1.36, .02), W(1.52, -.5), W(1.3, -.98), W(.86, -1.04), W(.6, -.66)])], skin, 1);
        for (const v of [-.3, -.56, -.8]) pen.line(curve([W(1.5 + v * .06, v - .1), W(1.22, v - .02), W(1.08, v + .06)]), .7);   // the folded fingers
      }
      const r0 = .185 * w, r1 = .165 * w, r2 = .14 * w * (1 + .1 * press);
      pen.shape([capsule(B, Kn, r0, r1), capsule(Kn, T, r1, r2)], skin, 1);
      const u = norm(sub(T, Kn)), nrm = [u[1], -u[0]], up = nrm[1] < 0 ? nrm : [-nrm[0], -nrm[1]];
      const P2 = (a, b) => [T[0] + u[0] * a * w + up[0] * b * w, T[1] + u[1] * a * w + up[1] * b * w];
      pen.line(curve([P2(-.20, .105), P2(-.06, .135), P2(.07, .085)]), .7);                        // the thumbnail's edge
      pen.line(curve([[Kn[0] + up[0] * r1 * .2, Kn[1] + up[1] * r1 * .2], [Kn[0] + up[0] * r1 * .75, Kn[1] + up[1] * r1 * .75]]), .7);   // the knuckle
    }
    g.restore();
    const pg = q => { const r = M.transformPoint(new DOMPoint(q[0], q[1])), a = [r.x, r.y]; a.x = r.x; a.y = r.y; return a; };
    return { phone: { x, y, s: w / 50, rot, w, h }, thumb: pg(T), press, shake: { x: sk * .8, y: -sk * .55 } };
  }
  E.add('noraHand', noraHand);

  // ------------------------------------------------------------------ Nora at ten in the top bunk (row 32)
  // noraBunk(g, {x, y, scale, facing, drawing | t, blanket, pillow}): (x, y) = the mattress line under the middle of
  // her pillow (Sets' bunkRoom anchors.top.head); she lies with her feet towards `facing` (+1 = right). The set draws
  // the mattress and the pillow; she, her blanket and the dent she makes in the pillow are drawn here, over them.
  // drawings: 0 asleep on her side, 1 rolling over, 2 smiling into her pillow, 3 one eye open.
  const BUNK = { loop: false, keys: [{ fr: 12 }, { fr: 2 }, { fr: 12 }, { fr: 12 }] };
  // which drawing at t (s): on 2s, frames = fr x 2 each (24, 4, 24, 24), holds on the last; offset in drawings
  const bunkAt = (t, off) => { let f = clamp(Math.floor(t * 24 + 1e-6) + (off || 0) * 2, 0, 75), i = 0; while (i < 3 && f >= BUNK.keys[i].fr * 2) { f -= BUNK.keys[i].fr * 2; i++; } return i; };
  function noraBunk(g, o) {
    o = o || {};
    const ch = E.cast.nora10, sc = o.scale == null ? E.SCALE.adult : o.scale, f = o.facing < 0 ? -1 : 1, hh = ch.head;
    const d = clamp(o.drawing != null ? o.drawing | 0 : o.t != null ? bunkAt(o.t, o.offset) : 0, 0, 3);
    const lw = o.lw || 2.6 * Math.pow(sc, .6), blanket = K.col(o.blanket, 'plumPale', 'noraBunk blanket'), pillow = K.col(o.pillow, 'line', 'noraBunk pillow');
    const M0 = g.getTransform(), k0 = Math.sqrt(Math.abs(M0.a * M0.d - M0.b * M0.c)) || 1, lwPx = lw * k0;
    const M = M0.translate(o.x || 0, o.y || 0).scale(sc * f, sc);   // rig units; x to her feet, the mattress at y = 0
    const prone = d >= 2, st = { eye: d === 3 ? 'dot' : 'closed', brow: d === 3 ? [-.01, -.03, -.03] : [.01, .012, .01], mouth: d === 0 ? 'rest' : d === 1 ? 'soft' : 'smile', gaze: d === 3 ? [.0, .034] : null, jaw: 0, mk: 1 };
    const Lb = ch.torso + ch.leg + ch.ankle, x0 = 46, top = prone ? 50 : d === 1 ? 62 : 70;   // the body's length from the neck; its height under the blanket
    inFrame(g, M, lwPx, pen => {
      const gg = pen.g;
      // her body under the blanket: shoulder, waist, hip, knees, feet
      const hump = [[x0 - 6, 0, 1], [x0 - 8, -top * .62], [x0 + 22, -top], [x0 + 74, -top * .93], [x0 + ch.torso * .78, -top * (prone ? .86 : .78)], [x0 + ch.torso + 16, -top * (prone ? .9 : .98)],
        [x0 + ch.torso + ch.leg * .46, -top * (prone ? .62 : .8)], [x0 + Lb - 60, -top * .5], [x0 + Lb - 14, -top * .56], [x0 + Lb + 6, -top * .3], [x0 + Lb + 8, 0, 1]];
      // the pyjama shoulder shows above the blanket's edge
      pen.shape([blob([[x0 - 10, 0, 1], [x0 - 12, -top * .6], [x0 + 20, -top * 1.0], [x0 + 60, -top * .96], [x0 + 70, 0, 1]])], ch.top.color, 1);
      gg.save(); gg.clip(blob([[x0 - 10, 0, 1], [x0 - 12, -top * .6], [x0 + 20, -top * 1.0], [x0 + 60, -top * .96], [x0 + 70, 0, 1]]));
      for (let x = x0 - 6; x < x0 + 70; x += 12) pen.line(curve([[x, -top * 1.05], [x + 5, -top * .5], [x + 2, 0]]), 1.25, TOK.slate);
      gg.restore();
      const bl = blob([[x0 + 44, 0, 1], [x0 + 40, -top * .7], [x0 + 52, -top * 1.02]].concat(hump.slice(3)));
      pen.shape([bl], blanket, 1);
      pen.line(curve([[x0 + 52, -top * 1.0], [x0 + 60, -top * .55], [x0 + 50, -6]]), .9);                                             // the turned edge
      pen.line(curve([[x0 + ch.torso + 30, -top * .55], [x0 + ch.torso + 90, -top * .4], [x0 + ch.torso + 150, -top * .34]]), .8);      // folds
      pen.line(curve([[x0 + ch.torso * .5, -top * .34], [x0 + ch.torso * .9, -top * .26]]), .8);
    });
    let arm = null;   // rolled over, both arms are under the blanket and the pillow
    // her head on the pillow
    const hx = prone ? 30 : 34, hy = prone ? -(40 + .30 * hh) : -(34 + .40 * hh);
    const Mh = prone || d === 1 ? M.multiply(new DOMMatrix([0, hh, hh, 0, hx, hy + (d === 1 ? -4 : 0)])).rotate(d === 1 ? 16 : 0)   // profile, the face turned down into the pillow
      : M.multiply(new DOMMatrix([0, -hh, hh, 0, hx, hy]));                                                                           // on her side, her face to us
    inFrame(g, Mh, lwPx, pen => (prone || d === 1) ? headProfile(pen, ch, st) : headFront(pen, ch, st));
    // the pillow comes up round her cheek once she has rolled into it
    inFrame(g, M, lwPx, pen => {
      if (prone) {
        const py = hy + .44 * hh;
        pen.g.fillStyle = pillow; pen.g.strokeStyle = pillow;
        pen.shape([blob([[-64, py + 10, 1], [-58, py - 2], [-34, py - 8], [-8, py - 1], [4, py + 6], [18, py + 3], [34, py + 12, 1], [30, -2, 1], [-66, -2, 1]])], pillow, 0);
        pen.line(curve([[-58, py - 2], [-34, py - 8], [-8, py - 1], [4, py + 6], [18, py + 3]]), .9, TOK.plumPale);
      }
      if (prone) return;
      // asleep on her side: her arm out of the blanket, the hand by her chin on the pillow
      const A0 = [x0 + 30, -top * .7], A1 = [x0 + 4, -22], A2 = [x0 - 44, -30];
      pen.shape([capsule(A0, A1, ch.armW.up * .62, ch.armW.el * .62), capsule(A1, A2, ch.armW.el * .62, ch.armW.wr * .62)], ch.top.color, 1);
      pen.line(curve([A0, A1, A2].map(q => [q[0] + 3, q[1] - 2])), 1.25, TOK.slate);
      const hd = norm(sub(A2, A1)), H = ch.hand;
      pen.shape([blob([[A2[0] - hd[1] * 8, A2[1] + hd[0] * 8], [A2[0] + hd[0] * H * .34 - hd[1] * 10, A2[1] + hd[1] * H * .34 + hd[0] * 10], [A2[0] + hd[0] * H * .58, A2[1] + hd[1] * H * .58],
        [A2[0] + hd[0] * H * .34 + hd[1] * 10, A2[1] + hd[1] * H * .34 - hd[0] * 10], [A2[0] + hd[1] * 8, A2[1] - hd[0] * 8]])], ch.skin, 1);
      arm = A2;
    });
    const inv = M0.inverse(), pt = (Mx, q) => { const r = inv.multiply(Mx).transformPoint(new DOMPoint(q[0], q[1])), a = [r.x, r.y]; a.x = r.x; a.y = r.y; return a; };
    const F = FACE[ch.age], front = !(prone || d === 1);
    return { drawing: d, drawings: 4, head: pt(Mh, [0, -.5]), eye: pt(Mh, front ? [-F.front.ex, F.front.ey] : [F.eye[0], F.eye[1]]), mouth: pt(Mh, front ? MCF : MC), hand: arm ? pt(M, arm) : null, feet: pt(M, [x0 + Lb, 0]) };
  }
  E.add('noraBunk', noraBunk);

  // ------------------------------------------------------------------ the song: which mouth at time t
  // noraSing(t, song) -> {sing, syllable, u}: t = seconds from the first syllable; song = {at: [...], len: [...]} in
  // seconds (src/ep02_common.js's EP.SONG; the default is the same line at 72 bpm). sing is what her figure and
  // noraFace take: 'breath' for the .4 s before the line, 0..6 while a syllable sounds, 'rest' between and after.
  const BEAT = 60 / 72, SONG = { at: [0, .5, 1, 2, 2.5, 3, 4].map(v => v * BEAT), len: [.5, .5, 1, .5, .5, 1, 3].map(v => v * BEAT) };
  function noraSing(t, song) {
    const s = song && song.at ? song : SONG, n = s.at.length;
    if (t < 0) return { sing: t >= -(s.breath == null ? .4 : s.breath) ? 'breath' : 'rest', syllable: -1, u: 0 };
    for (let i = n - 1; i >= 0; i--) if (t >= s.at[i]) {
      const u = (t - s.at[i]) / s.len[i];
      if (u < 1 || (i < n - 1 && s.at[i + 1] - s.at[i] - s.len[i] < .13)) return { sing: i, syllable: i, u: Math.min(1, u) };
      return { sing: 'rest', syllable: i, u: 1 };
    }
    return { sing: 'rest', syllable: -1, u: 0 };
  }
  E.add('noraSing', noraSing);
})(typeof window !== 'undefined' ? window : globalThis);
