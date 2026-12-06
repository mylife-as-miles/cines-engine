/* =====================================================================================
   POPP — the Pop Test character rig                                   kit/pop_people.js
   =====================================================================================
   A plain script: it attaches one global, POPP, and draws into a Canvas 2D context
   (made for 1920×1080 frames). Deterministic: no Math.random, no clock; motion is
   picked from `t` stepped to 12 fps (Math.floor(t * 12)).

   ---- Drawing a character ------------------------------------------------------------
   POPP.figure(g, who, opts) -> info
     who      cast id: 'dex' (you) 'rosa' (grandma) 'mo' (uncle) 'lena' (auntie) 'pip' (kid)
              'bo' (teen cousin) 'zuzu' (little one) 'biscuit' (dog), or a spec (POPP.variant()).
              Round-1 ids still work for this round only: dele→dex, femi→mo, mira→lena (POPP.aliases).
     opts
       x, y       canvas position of the FEET (ground point between the feet).
       scale      1 = cast height in px (Dex ≈ 660 px tall). Default 1.
       facing     1 = right (default), -1 = left.
       pose       standing: 'stand' 'lean' 'walk' 'run' 'jump' 'slouch' 'dance' 'dance_a' 'dance_b'
                  'phone' 'shrug' 'point' 'hug' 'wave' 'ask' (lean in and ask) 'pop' (squash,
                  stretch + burst, overshoot, settle) 'look' (head turn to camera: profile, ONE smear
                  drawing, front + overshoot, settle).
                  seated (take opts.seat / opts.table, below): 'sit' (lounge) 'sit_table' (forearms on
                  the table) 'sit_eat' (fork at plate, lift + smear, at mouth, chew, chew) 'sit_reach'
                  (one-shot: reach, stab, lift with potato, back; aim it with reachF) 'sit_chin' (chin on
                  hand, elbow on table) 'sit_phone' (phone in the lap, under the table) 'sit_ask' (lean
                  in, palm up) 'sit_offer' (one-shot: slide something across the top) 'sit_pop'.
                  Legacy, no one owns a board now: 'skate' 'skate_push' 'skate_glide'.
                  The dog: 'stand' 'walk' 'run' 'sit' 'jump' 'beg' 'catch' (sits up, snaps a potato).
       phase      0..1 — picks the drawing in a cycle (walk: 8 drawings, phase .5 = 5th).
       drawing    integer — picks the drawing directly (wins over phase and t).
       t          seconds — plays the pose: frame = floor(t*12); cycles loop, one-shots play once
                  and hold. With no phase/drawing/t you get the pose's hero drawing.
       offset     frames to add to the t clock (desync two people doing the same pose).
       expr       'neutral' 'smile' 'grin' 'shout' 'o' 'smug' 'bored' 'happy' 'squint' 'meh' 'blank'
                  'cool' 'wink' 'sleepy' 'ask' 'chew' 'chew2' 'mm' (default: the pose's or the cast's).
       look       0 profile/three-quarter .. 1 to camera on ANY pose; 'smear' (or .5) = the smear drawing.
       absent     outline-only parts, drawn in absentColor with no fill:
                  true | 'hand' (the front hand + what it holds) 'hands' 'arms' 'legs' (incl. hips and
                  shoes) 'shoes' 'body' 'head' 'hair' 'hat' 'mouth' 'torso' 'legB' 'legF' 'armB' 'armF'
                  'handB' 'handF' 'shoeB' 'shoeF' 'prop', a list of them, or everything EXCEPT some:
                  'allButMouth' | 'allBut:mouth,hat' | { except: ['mouth'] } (solid parts on top).
       absentColor  '#fff' (default) or any colour.   absentFill  a colour: absent parts stay opaque
                  (filled with it, e.g. the field colour) instead of showing what is behind.
       holding    'phone' | 'tote' | 'cup' | 'fork' | 'forkPotato' | 'board' — in the back hand.
       fork       true (default: the rig draws the fork) | false (fist only; info.fork* say where)
                  | (g, f) => {}: draw your own fork between the arm and the fist, f = {grip, tip, rot,
                  len, scale, potato} in page px; POPW.fork(g, f.grip[0], f.grip[1], f.scale, {rot: f.rot,
                  potato: f.potato}) fits exactly.
       layer      'back' | 'body' | 'arms' | 'front' — parts behind the body plane, the body, the arms
                  in front, or body+arms (a hug: A back, B back, A body, B body, A arms, B arms).
                  'table' — only arms whose hand is on/above the tabletop, clipped below the table's
                  back edge: draw the figure, then the table slab, then the figure again with
                  layer:'table' (plates go between), so forearms and forks sit ON the table and a
                  phone in the lap stays under it.
       seat       (seated poses) a number = seat height in px above y, or a seat-top anchor
                  {x, y, floor?, facing?} such as POPW.dining's anchors.seats[i]: then x, y and facing
                  come from it, the pelvis sits on it, feet go to the floor and DANGLE when the legs are
                  too short (Pip, Rosa on boost cushions). With no seat the root is [-.06, -.48] leg
                  lengths above the ankles, as in round 1 (so POPW.sitAt still lines up).
       table      { top: canvas y } | { h: px above y } | a POPW table anchor {y: front edge, back}
                  (+ dx: px from the seat to where the forearms start; depth: x foreshortening of
                  thighs and reach, default .5 for a POPW far-side table, else 1). Pass
                  D.anchors.table as it is (POPW maps .back to output px).
       reachF, reachB   canvas points: that hand (or its fork TIP) goes there (fork reach to a plate).
       mod        a partial pose deep-merged over the drawing (same units as the pose table below).
       lw         line width in px at this scale (default 2.6 * scale^0.6).
       smear      false: suppress smear streaks.         noBoard   legacy skate poses only.
     info (canvas coordinates): { head (top of head), face, mouth, handB, handF, footB, footF, hip,
       chest, top, drawing, drawings; seated: seat, table; with a fork: fork (tip), forkGrip,
       forkRot (POPW.fork rot: 0 = tines up, clockwise), forkLen, forkScale }

   ---- Other calls ---------------------------------------------------------------------
   POPP.cast / POPP.ids / POPP.aliases   specs by id; the v2 id list; round-1 aliases.
   POPP.poses / POPP.dogPoses            pose names. POPP.drawings(pose, who) = drawings in it.
   POPP.stride(who, pose, scale)  px the body travels per drawing (walk/run), so feet stay planted.
   POPP.hand(g, x, y, shape, {size, angle, skin, facing, tt, forkAngle, fork}) -> {grip, tip?, rot?,
                                  len?, scale?}   a standalone hand. Shapes: 'open' 'wave' 'palm'
                                  'relax' 'point' 'fist' 'peace' 'phone' 'grip' 'thumb' 'fork' 'forkP'.
   POPP.board(g, x, y, {length, color, angle})   legacy skateboard prop.
   POPP.variant(id, changes)      a deep-merged copy of a cast spec (recolour, re-dress).
   POPP.PAL, POPP.HAND_SHAPES, POPP.FORK (fork geometry in hand sizes from the wrist).

   ---- Brain Dose Ep01 (added; nothing above changes) ------------------------------------
   Cast POPP.ep01 = ['sam', 'guard', 'futuresam']. Drawn in editorial colours in both palettes (setPalette
   leaves them alone). Same scale value = correct relative size (the guard is half Sam's height).
   Extra opts:
       view       'front' | 'back' on any pose (squares the body; front also turns the head to camera).
       shoes      Sam: 'battered' (default) | 'yellow' | 'scuffed' (yellow + the toe scuff on leg F, his left when he
                  walks screen right; last shot only).
       scuff      0 | 1 | 2  the scuff's two drawings (ink at 60%), on any shoe state.
       holdF/holdB  a prop in that hand: 'stamp' 'pen' 'card' 'plate' 'teacup' 'teapot', 'phone' (lying on an open
                    palm, drawn over the hand; Ep01 §12), 'hammer' (Ep01 §7), 'wplate' / 'wdome' (World's
                    plateUnderGlass plate / dome: nothing drawn, info.propF / propB = where the page draws them; Ep01
                    §11, see below), or a function
                  (g, {wrist, fist, angle, H, side}) drawn in page px. Keys may set q.cupTilt, q.potTilt,
                  q.spout (-1 = spout back toward the body); a 'card' key may set q.cs / cv / cu / csy (Ep01 §12).
                  A function may return the prop's centre ([x, y] or {x, y}, page px): that becomes info.propF/B.
       hatTilt    the guard's kepi tilt in degrees (0 straight; 4-6 "slightly crooked"; 9 knocked).
       plateS     World's plateUnderGlass s (page) for 'wplate' / 'wdome' (default .5 at EP.S x .78 = .689 x scale).
   Blazer fields (the guard's spec): top.badge (brass shield on his left breast) and top.radio (black two-way radio
       at the belt, short antenna); unset = not drawn. They are what make him read "security", not "doorman".
   Extra info: toeF, toeB (shoe toe tips), propF, propB (stamp face, pen tip, card centre, cup rim, spout tip,
       phone screen centre: a 'phone' hand whose key sets aX.glint, or holdF 'phone'; the hammer's striking face), hatTop,
       view; extents (opts.extents or a pose with extents: true: {hip, shoulder} = {y, x0, x1}, the silhouette's edges on
       those lines); carry, carryScale, carryFlip (a key with carry: 1; Ep01 §7); spout / cupRim (the same points as
       propB / propF whenever the teapot / teacup is held; Ep01 §14); lap (every seated pose: the top of the near thigh's
       trouser line, 55% of the way from hip to knee; Ep01 §12).
   Poses (v2 versions below): turnaround (drawings 0-3: front, three-quarter, profile, back), reach_shoes, retreat, shoe_on, push,
       wedged, sit_lace, lift_pair, plan, stroll (Sam); guard_stand, hat_fix, heel_click, rope, usher, stamp,
       trolley, place, look_up (guard); cloud_sit, sip, sign, pour (Future Sam; pass seat {x, y, floor} so
       the legs dangle; v2: catch_sign_v2, accept_v2, pour_v2 below; the guard's v2 trolley_v2, trolley_stop_v2,
       place_v2, plate_walk_v2, place_plate_v2 below; §15: Future Sam's cloud_stand_v2, Sam's stack_catch_v2; §11 3E: Sam's
       push_block_v2, push_end_v2; §18: Sam's tuesday_go_v2, lid_open_v2, lift_v2, lace_v2 and hero shoes below;
       §19 the v2 fix round: Sam's look_up_v2, stroll_v2, toe_catch_v2, fixes to phone_v2 4, wedged_v2 9-13, think_v2
       6-20, shoe_on_v3 5; the guard's polish_v2, polish_rub_v2, finger_rule_v2, hat_fix_v3, look_vacancy_v2; head.flip;
       the v2.1 patch: think_v2 19, shoe_on_v3 2-5, the hero shoe's scuff 'smudge').
       New exprs: longing guilty polite hopeful calm serene
       deadpan proud fussy wistful notice (deadpanb, strain, strainb, wince: see the Ep01 full production sections).
   Shoe yellow is read at draw time from POPW.C.shoe / shoeShade when present, else POPP.EP01 (#F8CC00 / #E0B000).

   ---- Rig v2: deformation, 1s and follow-through (added; every older call draws the same pixels) ----------
   Poses (the Ep01 pilot, 00:00-00:45; POPP.v2 lists them):
       Sam    reach_v2 (the shoulder leads, torso stretches, fingers splay oversized, stops a hand short)
              > retreat_v2 (snap recoil on 1s: a multiples smear, a brush-trail smear, the arm back along its arc to
              the hip, recoil past rest, overshoot, settle) > shoe_on_v2 (sigh, weight onto one foot, tug, wobble,
              heel in, stomp, resigned). hesitate_v2: a weight-shift loop with uneven shoulders.
       guard  hat_fix_v2 (crooked, snap up, two fussy tugs, the kepi lags as he lets go, proud), heel_clicks_v2
              (two little clicks), rope_v2 (the hook onto the right post: anticipation, a reach, a stretch on
              tiptoe, strain, click, back on his heels; re-aimed in revision 2, see below), promoted_v2 (the proud
              heel click: dip, launch, apex, land, hold).
       The old `retreat` was fixed in place (same 3 drawings and counts): pure recoil, no hands at the chin.
   Timing: you pick the drawing; the pose says how long each one wants.
       drawing          integer, as before (the caller decides 2s or 1s).
       POPP.exposure(pose)        -> [{drawing, frames (at 24 fps), ones, hold}] per drawing.
       POPP.drawingAt(pose, t, offset) -> {drawing, ones, frame, frames, done, total}: the 24 fps clock. A key
                        with `ones: n` shows for n frames (on 1s); any other key for 2 x fr frames (on 2s).
                        One-shots stop on the last drawing (done), loops wrap. offset is in 12 fps frames.
       opts.t           on a v2 pose (any pose with ones keys) plays through drawingAt; older poses keep floor(t*12).
       On 1s (ones keys): the retreat smears, recoil and overshoot; the hat snap-up and both tugs; every heel-click
       dip, click and land; the rope stretch start and the click; the promoted dip, launch, apex and land.
       Everything else, the holds and the slow weight shifts stay on 2s. Inside a cue's `ones` window the pilot
       uses floor(t*24) for every layer; outside it floor(t*12) (team notes, "Episode 01 pilot").
   Key fields (in a pose key or opts.mod):
       tst      torso stretch (1.14 = 14% longer and thinner; .92 = squashed and wider).
       bend     spine curve in degrees: the pelvis keeps lean, the chest goes to lean + bend (a C or reverse C).
       skew     shear in degrees about the feet (seat when seated): the body trails a fast move.
       settle   1 = a rest drawing: no follow-through on it.
     arm keys (aB / aF):
       lead     the shoulder moves toward the hand, in shoulder half-widths (.3-.7 for a reach).
       up       that shoulder alone rises (+) or drops (-), in shrug units (asymmetric shoulders).
       st       arm stretch (.22 = 22% longer, thinner). hk  hand size (1.3 = 30% bigger).
       splay    finger spread (1.7 = wide). fing  finger length (1.25).
     smear: [{limb, from, via?, type?, n?}]  type 'multi' (n ghost arms along the arc), 'stretch' (one rubber arm
              through the arc), 'brush' (n painted streaks + two ink lines); no type = the original ribbon.
              from / via are hand targets in the same units as the arm key (the arc the hand came along).
   Pose fields: follow: true (cloth follow-through on), after: 'pose' (the drawing before this pose's first is that
       pose's last, so the cloth carries over a cut between poses), plus the usual loop / hero / keys.
   Follow-through (overlapping action): with a cast `cloth` spec ({hem, tails, sleeve, flap, hat} gains; Sam and
       the guard have one), each drawing lags the last two drawings: the vest hem / coat tails swing, the rolled
       sleeves and trouser flaps trail sideways, the kepi tips and lifts a drawing behind the head.
       opts.follow true | false forces it on or off for any pose. info.follow = {hem, arms, legs, hat, hatLift}.

   ---- Pilot revision 2: the wardrobe half (added; older calls draw the same pixels except where listed) ------
   Sam's feet (Ep01 cast with shoeStates; POPP.shoeStates(id) lists them: battered yellow scuffed socks):
       opts.shoes 'socks' / opts.feet 'socks'   oatmeal socks (#CFC8BC), no shoes (redrawn in Ep01 full production,
                        below: no sole, a toe bump, the ribbed cuff under a lifted hem).
                        opts.feet as a string is the same as opts.shoes.
       per foot         opts.feet {B, F} or a key's feet {B, F}: any state, or '<state>_half' = toe in, heel out
                        (the shoe sits .12 shoe forward with its heel counter trodden flat, the sock heel standing
                        on it and bulging out behind). opts win over the key; the key wins over opts.shoes.
       opts.pair        the battered pair waiting on the floor (Sam only): true = what the key says (pair: 'BF' |
                        'B' | 'F' | ''; default 'BF'), or a string to force it. It sits on World's L.rest (POPW
                        wardrobe battered: 'resting', anchors.batteredRest) when Sam stands at his wardrobe mark
                        (1520, 930), facing -1, scale EP01.SAM_SCALE: B = the far shoe, F = the near one.
       info.pairMarks {B, F}  each waiting shoe's ground point under the ankle, page px (with opts.pair or feet keys).
       info.afterShoes        where his root stands after shoe_on_v3 (SAM_PAIR_AFTER, .65 leg behind opts.x):
                        x 1712 at the wardrobe mark. info.pair = the shoes drawn on the floor.
   Stance: tuck (0-1) settles the shoulders into the top (joints in and down) so hanging arms sit against it.
       stand_v2 = SAM1, the straighter idle: knees straight (root -.985, feet under the hips), tuck .7, hands
       against the vest, the far arm behind the body; two drawings (a slow breath), for holds and sheets only.
   Sleeve fix: a shrug above .4 now raises the shoulders only .12 as fast (the neck sinks instead) and slims the
       sleeve cap (never narrower than the arm). It used to stand the sleeves up in tall arches beside the head.
       Changed renders: shrug drawings 1-4 for every cast member, and any opts.mod with shrug > .4 (EP01's custom
       RECOIL drawings 0 and 1). Everything else is pixel-identical.
   New key fields: fol (scales that drawing's follow-through, e.g. .35 on a travelling drawing), feet, pair.
   New hand shape 'salute' (a flat blade, fingers together). New expr 'disgust' (flat lids, brows down and in,
       a sneer). info.tipF / tipB: a pointing hand's index fingertip (v2 poses, or opts.tips).
   Poses (POPP.v2; frames at 24 fps; drawings on 2s unless marked 1s):
       think_v2     27 drawings, 140 frames (00:18.75 to reach_v2 at 00:24.58), in socks. Starts on hesitate_v2
                    drawing 0 (after: 'hesitate_v2'), straightens (8), glance 18 (1s), the look, away 36 (1s),
                    the innocent hold with hands behind his back, heel-to-toe rocks 58-97, the vest tug 98 (tug on
                    1s at 102), a sidelong look 108, the second look 114, the lean 120, catch 131 (1s), and from 136
                    reach_v2 drawing 0 exactly (SAMU since Ep01 full production).
       shoe_on_v3   10 drawings, 58 frames (after: 'retreat_v2'), socks to the battered pair at opts.pair: the
                    sigh (0), backs up with his eyes on the box (8), toe in (14, F half on, drawn out of the pair:
                    v2.1), the heel tug (20), heel
                    in (26, 1s), stomp (28, 1s), the far foot toe in (30), wiggled in (34, 1s), the weight drops
                    (36), resigned SAM1 at afterShoes (42, hold). Every key sets both feet and the pair.
       inspect      4 drawings, 24 frames: leans in to a pop-up at head height camera left, hands behind his back,
                    squints (hold).
       brushoff     6 drawings, 28 frames (after: 'inspect'): straightens, palm down, the wrist cocks (1s), the
                    flick with a brush smear (1s), the wrist trails (1s), chin up (hold). One hand; no spread arms.
       finger_push  8 drawings, 38 frames: considers, the finger up, on the edge (10), it starts to go (14), push
                    (18, 1s), past it (20, 1s), back, smug (hold). info.tipF = the fingertip; the edge target is
                    aF h [.80, .02] (shoulder height, about 28 px lower per +.1 of h[1] at SAM_SCALE).
       recoil_v2    8 drawings, 30 frames, on 1s to frame 12 (was 29 / 11: see below): a freeze, the snap back (brush smear), the extreme
                    (fending hand, the other fist clutching the vest), a three-drawing shudder, disdain, the hand
                    stays up (hold). Head travels up to ~245 px behind opts.x at SAM_SCALE.
       salute_v2    the guard, 4 drawings, 26 frames (after: 'promoted_v2'): starts on promoted_v2's click (its
                    drawing 3), the hand snaps to the brim (brush smear, 1s), land (1s), chest up (1s), held.
       promoted_v3  = promoted_v2 drawings 0-2 + salute_v2 (7 drawings, 34 frames; the click is drawing 3).
       rope_v2      re-aimed: from the guard's wardrobe mark (1256, 956), facing -1, SAM_SCALE, the strain drawing
                    (4) puts handF on the right post's hook (1114, 804) within 2 px; drawings 2-6 changed.

   ---- Ep01 full production: the pilot's last fixes (Gemini's catches, Look's parity ask, the sock) ---------------
   Every pose outside POPP.v2 draws the same pixels as pilot revision 2 (8232 renders hashed, all cast, 4 variants)
   and the pop-test baseline frames are identical. Changes, all in Sam's pilot poses:
   Front-facing sleeves (rig): a front-facing Sam (head.front >= .5, opts.look, or view 'front'; Sam and Future Sam,
       the vest model) keeps both upper sleeves on the front layer at the vest's shoulder line. An arm marked z 'back'
       that hangs (hand at or below the waist, no at / ft / tb / k target) gets its shoulder joint .03 arm out to the
       vest's edge and its elbow at the side of the vest (.11 arm out when the hand is behind his back, .035 when it
       hangs), a crisper elbow (rr .4), and its upper sleeve is repainted over the vest after the torso (shoulder to
       just past the elbow, same widths as the arm). The forearm and hand stay behind. opts.frontSleeves false =
       the old drawing. Changes only front-facing drawings with a hanging 'back' arm: in the kit, think_v2 5-20.
   Stance (rig poses): SAMU = SAM0's look on SAM1's upright posture (root -.985, feet under the hips, tuck .7, the
       far arm behind). hesitate_v2 (the fold's stance) is rebuilt on it: the same 4-drawing weight shift, 10 frames,
       hip to hip over feet under the hips. think_v2 stands on SAM1's feet and root throughout (the rocks rise to
       -1.0 and sink to -.976), its hands-behind drawings clasp at the small of the back (out of sight), and it ends
       on SAMU. reach_v2 0-1 = SAMU (eyes on the shoes; a small sink back, tuck .55), 2 = the step into the reach
       (feet .22/-.26, tuck .35, far arm behind); 3-6 unchanged (3-4 differ only by follow-through). retreat_v2 3-5:
       sleeves tucked in (tuck .4-.6), the far arm behind, root up to -.958 (the feet stay: shoe_on_v3 starts there).
   Socks: drawSock redrawn so it reads as fabric, not a pale sneaker: no sole edge; a foot shorter and lower than a
       shoe with a soft toe bump and one toe crease; the ankle shows, with a ribbed cuff band (rib lines along the
       shin, a cuff seam, the band 38% toward the shade #B4AC9F). On a socked foot the trouser hem rides .06 shoe
       above the ankle point (it was .72 ankle below it) so the cuff is seen. Colour unchanged: #CFC8BC.
   recoil_v2: drawing 0 (the freeze) is 3 frames on 1s (was 2), so the 1s sum to 12 and the 2s drawings that
       follow keep the start's parity (Look can drop its one-frame hold). 30 frames.
   POPP.feetAt(pose, d) = {B, F, pair}: a drawing's per-foot shoe state and the floor pair ('BF' | 'B' | ''; B = the
       far shoe, F = the near one) without drawing. For shoe_on_v3: d0-1 pair BF, d2-5 pair B (F on the foot from
       d2, half on to d3), d6-9 pair '' (B half on at d6). d5 was '' from the §19 v2 fix to v2.1, and 'B' before and
       after. A page drawing the pair itself hides the missing letters.
   Changed v2 renders (hashed both facings, battered and socks): every socks drawing; think_v2 all; hesitate_v2 all;
       reach_v2 0-4; retreat_v2 3-5; shoe_on_v3 0-5 (socks) and shoe_on_v2 0-1 (follow-through after retreat_v2).
       Guard poses unchanged.

   ---- Ep01 full production, §3-4: the friend, seen from directly above ---------------------------------------
   POPP.cast.friend (new; not in POPP.ids or POPP.ep01, so nothing that lists the cast changes): the editorial dinner
       guest. Green-grey jumper #8C9E92 (shade #78897E, cream collar #E9DFCA under it), hair near-black #231A17 in a top
       bun (highlight #3A2C26), skin #8A573A, dark lace-ups. No salmon, lavender, shoe yellow, navy or forest on her.
       The side rig draws her too (figure(g, 'friend', ...)); her front head is what td_look_up shows.
   POPP.topdown(g, who, o) -> info. The diner from straight overhead at a POPW.dinnerTop seat: o.seat = the anchor
       {x, y, s, rot} (dinnerTop(...).friendSeat: rot π; youSeat works too), or o.x / o.y / o.s / o.rot; o.scale
       multiplies s (built for s .75-1.6). Draws the shoulders and back, both arms (sleeves pushed up), hands (palm down,
       a top-down hand), the head (the crown and bun; the face in td_look_up). The chair and table are World's.
       o.pose (a name below), o.drawing or o.t (seconds; POPP.exposure / drawingAt / drawings take these names).
       o.fork: true (default: the kit's fork in her left fist) | false (none drawn; info.fork still set) |
       fn(g, {grip, tip, rot, len, scale}) in page px. o.glass: fn(g, {x, y, s, lift}) draws the glass she lifts in
       td_clink, under her fingers (POPW.glassTop(g, x, y, .8 * s, ...) matches the table's glass, s includes the
       lift's 1 + .25 lift); without it none is drawn.
       o.up 0 | .5 | 1 overrides the head (1 = her face up to camera in any pose, e.g. a wave after td_look_up).
       World's table still draws the friend's own fork (left of her plate) and glassL: hide them while she holds them.
       info (page px): hands {L, R} (hand centres; L = her left = screen right at rot π), wristL, wristR, fork (the
       tines' tip), forkGrip, glass {x, y, s, lift} (td_clink only), head (crown centre), face (when the face is up),
       drawing, drawings.
       Poses (24 fps; frames per drawing; 1s marked o):
       td_idle      12, 12 (loop)                    a breath; fork in her left hand resting on the plate's edge.
       td_fork_tap  4, 4, 4 (loop)                   the fork lifts and taps the plate: tap = drawing 1 -> 2.
       td_glance    6, 4, 4, 16, 4, 8                the head turns to the bottle (her left, screen right) and back; on
                                                     it at drawing 3 (16 frames).
       td_look_up   6, 4, 24, 2, 24                  0 crown, 1 the in-between (face tipping up), 2 face to camera,
                                                     deadpan, 3 a blink, 4 deadpan again (hold or loop 4).
       td_wave      4, 4 (loop)                      the right hand raised by her face, palm up to camera, rocking.
       td_pea_push  4, 4, 4, 8                       the fork tip slides across the plate (info.fork for the pea).
       td_clink     4, 4, 1o, 1o, 12                 her right hand takes glassL (drawing 0 at the glass's spot), lifts
                                                     it over the table's middle (1), clinks at 2 (the 1s pair 2-3,
                                                     parity-safe), holds 4 (she leans in, head over her plate).

   ---- Ep01 full production, §12: Present Sam wedged (Look B, P1) -------------------------------------------------
   Staged at the mark (620, 930), facing +1, scale EP01's SAM_SCALE (.93); shoes as the page passes them. The phone
   is in his near hand (aF) in every drawing: a dark slab with a cool glint #CDD5DE (the round-1 phone hand's lilac
   glint stays for the pop-test cast; lavender is Future Sam's). info.propF = the screen centre (generous_v2: the
   phone lying on his palm, screen up). Exposures at 24 fps (o = on 1s; all 1s sums even, parity-safe):
   phone_v2     8, 6, 2o, 2o, 4, 16                  0 scrolling, 1 the thumb flicks, 2 the BUZZ (startle: the phone
                                                     jerks up, shoulders up, eyes wide, the far hand flinches), 3 the
                                                     overshoot, 4 settles, 5 reads it (hold). 38 frames.
   wedged_v2    H1 2o,4,12  H2 2o,4,12  H3 2o,4,12  H4 2o,4,12  hold 8,8
                drawings 0-2 H1 laundry on his back (shoved forward, squashed); 3-5 H2 groceries on his front
                (squeezed narrow and tall: tst 1.1-1.13, shrug .3, the far elbow pinned, the phone up at the chin);
                6-8 H3 envelopes on his head and back shoulder (ducks: shrug .5, neck .3-.5, 'wince' = one eye
                screwed shut); 9-11 H4 his far hand to his stomach, a hollow sag (bend -6 to -8); 12-13 the wedged
                hold (a breath; the eye darts forward 'strain' / back 'strainb'): loop 12-13. Impacts 0, 3, 6, 9;
                holds 2, 5, 8, 11. Each hit's hold is where the next hit starts.
                info.extents {hip, shoulder}: {y, x0, x1}, the silhouette's left and right edge on the hip (pelvis)
                and the near shoulder joint's line, device px; body and hands, props left out. Any pose gives it
                with opts.extents: true (wedged_v2 always does).
   generous_v2  6, 6, 6, 18 (1.5 s)                  0 a small gather from the phone hold, 1-2 the chin comes up,
                                                     eyes closed ('serene'), the phone hand opens palm up with the
                                                     phone lying on it, 3 the hold. holdF 'phone' = that palm phone.
   New expressions (any Ep01 cast): strain / strainb (worried brows, the eye to the front / back corner, the tight
   wavy mouth), wince (one eye screwed shut, brows pinched, a pulled mouth).

   ---- Ep01 full production, §7: the workers and the guard (Look, B + C) ------------------------------------------
   CAST.worker_a (broad, walrus moustache, sky boiler suit, white cap) and CAST.worker_b (lanky, beard, mint boiler
   suit, plum cap): editorial colours clear of terracotta, ochre, salmon, lavender, shoe yellow and Sam's navy. No
   logos: top.pen false (no pocket pen), a plain cap in profile and front view (acc.cap), top.armShade (a front
   sleeve's tone, so the near arm reads over a one-colour suit). At EP01.SAM_SCALE (.93) worker_a is 576 px to the
   top of his head, worker_b 597; the guard is 274 to his kepi top. Not in POPP.ids / POPP.ep01. Exposures at 24 fps
   (o = on 1s; every 1s sum even, parity-safe):
   work_stand_v2   24, 24 (loop)             the workers' idle.
   carry_v2        2 x 8 (a walk on 2s)      a column drum on the FAR shoulder, the far hand over it, the near arm
                   swinging. stride .15 leg (44 px worker_a, 49 px worker_b per drawing at .93). info.carry = World's
                   columnCarry origin (the top of the far shoulder; it bobs with the walk), carryScale its s (opts.carryK
                   scales the drum against him), carryFlip true when facing -1. info.carry is an [x, y] array (page px,
                   like every info point): draw POPW.columnCarry(g, carry[0], carry[1], carryScale, {flip: carryFlip})
                   BEFORE the figure.
   drill_v2        6, 1o x 6, 12             kneels at a drill lying on the floor: the near hand on its grip, the far
                   hand pressing on its top; 1-6 the rattle on 1s (pass World's drillT = t - .25 s, so his drawing i
                   rattles with the drill's drawing i), 7 the hold. opts.aimF = the drill's grip, aimB = the top of its
                   body (origin + (-14, -34) x its s). Without them he holds a drill drawn at s = 2.37 x his scale, its
                   origin at (269 x scale x facing, -2 x scale) from his mark (the set's s-1 drill is smaller than his hand).
   hammer_v2       6, 1o, 1o, 4 (loop, .5 s) cocked back, the swing (brush smear), the impact (sq), the rebound.
                   holdF 'hammer'; info.propF = the striking face. The impact puts propF on opts.aimF; with no aim, at
                   (280 x scale x facing, -500 x scale) from his mark = (+260, -465) at .93.
   startled_v2     4, 2o, 2o, 2o, 4, 16      a jolt off the floor (arms flung out, fingers spread), the overshoot,
                   the landing, a guilty hold. Pass holdF 'hammer' if he still has it.
   shuffle_off_v2  2 x 8 (a walk on 2s)      small guilty steps, head down, hands low. stride .1 leg (30 / 33 px at .93).
   usher_v2        4, 2o, 4, 2o (loop, .5 s) the guard's palms-out shoo: palms out, the shoo (1s) as one foot steps,
                   palms out, the shoo as the other steps. stride .06 leg (5.1 px per drawing at .93): tiny steps.
   usher_wobble_v2 2o, 2o, 4, 12             after usher_v2: he stops, the kepi tips 7, -5, 3, 0 degrees, hands
                   behind his back, proud.
   stamp_v2        6, 6, 1o, 1o, 6, 4, 16    0 eyes the card, 1 the stamp raised up in front, clear of his face,
                   2 the smear (a brush trail in his sleeve's colour), 3 SLAM (sq), 4 pressed, 5 lift, 6 proud.
                   info.propF = the stamp's face. Drawings 3-4 land it exactly on opts.aimF (any point 50-110 px in
                   front and 105-150 px up at .93 is in reach); with no aim, at (88 x scale x facing, -129 x scale) from
                   his mark = 82 px in front, 120 px up at .93 (from the guard mark (1240, 970) facing -1: (1158, 850)).
                   The smear ends 9 px above the contact, the lift 27 px above.
   New for any pose (old poses are unchanged):
     aX.at 'aim' + opts.aimF / aimB (canvas points or World anchors {x, y}): the wrist goes there + aX.ao (hand sizes),
         through this drawing's own air / sq / skew, so it lands exactly. aX.ap = the aim without opts (px at scale 1
         from the mark, +x = facing, the same transform). Never past the arm's reach: it stops short (propF / handF
         say where it got to). aX.h is used when neither is there.
     aX.ra: an absolute hand angle (degrees in the figure's frame: 0 = forward, 90 = down, -90 = up), so a held
         prop's working point sits a fixed offset from the wrist (the stamp: 1.27 hands straight down).
     aX.at 'carry' (aX.co: a point on the drum in its own px, aX.wo: an offset in hand sizes; key carry: 1); smear
         col: 'sleeve' | a colour (a brush trail in the sleeve's colour, for a gloved, long-sleeved arm).

   ---- Ep01 full production, §12-14: Future Sam on the cloud (Look B, P2 + P3) ------------------------------------
   Seated: opts.seat = POPW.cloud's seat {x, y, floor}, facing +1 as staged (-1 mirrors). Checked at .93, 1.04 (act 4's
   FS_S) and 1.6. Smear-free, all on 2s, every move eased (in-betweens sit near the extremes). Exposures at 24 fps:
   catch_sign_v2   6, 4, 10, 4, 8, 6, 4, 4, 4, 2 x 6, 4, 4, 8, 4, 24 (106 frames, 4.4 s; loop false)
                   0 looks up at the card drifting down (eyes open), 1 the hand rises, 2 reaches up, palm open: waits
                   (extend it until the card arrives; frame 10), 3 the CATCH (holdF 'card' from here; frame 20), 4 brings
                   it down and looks at it, 5 lays it on his near knee, 6 the far hand to his vest, 7 the pen out (holdB
                   'pen' from here), 8 the pen set on the line, 9-11 the SCRIBBLE LOOP (repeat 9-11 as often as needed),
                   12-14 the same loop further along the line, 15 the flourish up and off the end, 16 the TAP (frame 66),
                   17 pen up, satisfied, 18 lowers the card, 19 the card lying flat in his lap, the palm on it (hold).
                   The pen arm crosses IN FRONT of the body, elbow down (never over his head). info.propF = the card's
                   centre, info.propB = the pen's tip. Card and pen are both placed from the near knee, so the tip is
                   on the card's signing line at any seat height; opts.aimB (page px, e.g. World's card {pen} anchor as
                   its squiggle draws on) puts the tip there instead, the loop's small offsets kept.
                   The kit's card is 150 x 108 px at scale 1 = World's movingCard at s .5 x scale, white with a signing
                   line. For World's card pass holdF as a function: it also gets card {x, y, rot, s, sy, w, h}; draw
                   POPW.movingCard(g, card.x, card.y, card.s, {rot: card.rot, sy: card.sy, ...}) (sy .62 in 18, .3 in
                   19 = lying flat; World's {pose: {rot: 0, sy}} form draws the same) and return [card.x, card.y] for
                   info.propF.
   accept_v2       4, 6, 4, 20 (34 frames, 1.4 s; loop false)
                   0 the nod goes down, 1 the bottom (pleased), 2 back up, 3 rest (hold). Re-trigger it: t = the time
                   since the trigger (it holds 3 after); before the first trigger, drawing 3. The cup in his near hand
                   (holdF 'teacup', held by its handle; info.cupRim 90 px right of and 124 px above info.lap at scale 1,
                   so the cup clears an 84 px stack centred there), the pot resting on the cloud behind him (holdB).
   pour_v2         4, 6, 4, 8, 8, 4, 36, 4, 12, 6, 4, 6, 16 (118 frames, 4.9 s; loop false)
                   0 the pot comes round, 1 out beside the cup, level, 2 tips, 3 pouring, 4 pouring with a slow nod (loop
                   3-4), 5 the FREEZE: the eye slides to camera, 6 the head to camera, deadpan: the hold (36 = 18 drawings
                   on 2s, 1.5 s; extend it), 7 the head back, the eye last, 8 pouring as if nothing happened, 9 the pot
                   tips back up, 10 the cup goes down, 11 CLINK: on the saucer (frame 96), 12 settled.
                   The head reaches camera in two drawings and no smear (5 the eye, 6 the head). info.spout (the spout's
                   tip) and info.cupRim (the rim's centre) are identical in 3-8, so a frozen stream stays joined: the
                   spout 16 px left of and 55 px above the rim at scale 1. The set-down: the cup's bottom lands on
                   opts.aimF (World's cloud saucer anchor); without it, where that saucer sits on POPW.cloud at s 1.06 x
                   his scale (act 4's staging).
   New for any pose (old poses are unchanged):
     info.lap on every seated pose (see Extra info). On act 4's cloud at FS_S it sits 9 px right of and 14 px above the
         (hip.x + 92 x k, seat.y - 26 x k) point act 4 uses now.
     aX.kn 'F' | 'B': the hand at that knee + aX.ko (hand sizes; default [0, -.5]), never past the arm's reach; with
         at 'aim' it is the fallback when there is no aim.
     A 'card' key with aX.cs (size: 1 = the round-1 card), cv (its centre across the hand), cu (along the hand from the
         fist, hand sizes; default: held by its near edge) and csy (< 1: lying flat) draws a card with a signing line.
     expr 'deadpanb': deadpan with the eye at the back corner (a three-quarter head looking at camera).

   ---- Ep01 full production, §8 + §11: the guard and the cake (Look, D + F) -----------------------------------------
   Built at Look's marks (design px at 1920 x 1080) and checked there. Exposures at 24 fps; frame numbers count from
   the pose's start.
   trolley_v2      2 x 4 (loop, on 2s)       a scurry behind World's cakeTrolley (flip: true, pushed screen left):
                   2 drawings a step, one foot always down, the body leaning in, chin up, proud. stride .6234 leg =
                   53.3 px a drawing at .93 = 640 px/s, so x = trolleyX + 245 (the upright at +140, his fists 105 px
                   ahead) keeps his feet planted within 0.3 px. Both fists on the trolley's back upright: info.handF
                   about 125 px up (847-850 at feet y 970) and within 1 px of the upright's x, info.handB 40 px
                   above it and within 3 px, on every drawing. 0 F down, 1 F pushes off (B passes), 2 B down, 3 B pushes off.
   trolley_stop_v2 2, 2, 8 (loop false)      from the stop drawing: 0 brakes (heels in, leaning back off the push), 1
                   rebound, 2 settled, proud (held). The fists follow Look's jolt (the trolley 6 px on, then 3 back):
                   info.handF is on the upright in each drawing at x = 1625 (6-12 px lower than in the scurry).
   place_v2        4, 4, 2, 2, 4, 2, 2, 2, 2, 2, 2, 4, 16 (32 frames to the proud drawing; loop false; no prop)
                   "The try": the plinth top is above his kepi. 0 lets go of the trolley, eyes up (the gather), 1 the
                   step in, 2 rising, the arms going up, 3 on his toes, 4 the full stretch on tiptoe, both arms up and
                   on toward the plinth (behind the head: the face stays clear), 5-8 holding the strain (a 2-drawing
                   tremble), 9 back on his heels (frame 24: the dome lands), 10 a fussy tug of the blazer, 11 proud
                   (frame 28), 12 held. Facing -1 at (1625, 970), his fists reach x 1542-1579, y 669-683: still short
                   of the dome (its edge x 1488, rim y 631). hat_fix_v2 follows from the held drawing.
   plate_walk_v2   2 x 4 (loop, on 2s)       the walk-in to §11's first Saturday, the trolley_v2 scurry (stride .5566
                   leg = 37.1 px a drawing at EP.S x .78: x -140 to 380 in 14 drawings = 28 frames) with the plate
                   held out by its near rim (holdF 'wplate') and the dome hanging from its knob in the far hand, behind
                   him and clear of the floor (holdB 'wdome').
   place_plate_v2  2, 2, 4, 2, 2, 4, 4, 4, 2, 2, 8 (28 frames to the proud drawing; loop false)
                   0 arrives (a dip), 1 steps in and bows, the plate going down, 2 the plate on its spot (frame 4), 3
                   lets go and rises, the dome coming up behind, 4 the swing over (a brush smear), 5 the dome over the
                   plate (frame 12, 19 px up), 6 lowering (7 px up), 7 the dome down (frame 20), 8 lets go, a step back,
                   9 up, chest out, 10 proud (frame 28), held. Started at 6608: the plate lands 6612, the dome comes
                   over at 6620 and lands 6628, proud at 6636 (start at 6604 to land the plate on 6608).
                   info.propF (plate_walk_v2, drawings 0-2) = World's plateUnderGlass origin for the plate in his hand:
                   draw POPW.plateUnderGlass(g, propF[0], propF[1], plateS, {dome: false}); in drawing 2 it is the
                   plate's spot exactly ((507, 880) with the guard at (380, 880), facing +1, scale EP.S x .78); from 3
                   on draw the plate at the spot. info.propB (walk, drawings 0-7) = the dome's rim centre: draw
                   POPW.glassDome(g, propB[0], propB[1], plateS); in drawing 7 it is the spot exactly (= plateUnderGlass
                   with dome 1); from 8 on draw it there. Draw both BEFORE the figure (his hands go over them). Built
                   for plateS .5: at s .7 the dome is 153 px tall, 72% of him, and its knob 246 px up at domeFrom 140,
                   above his kepi (214 px), so he could not hold it by the knob.
   New for any pose (old poses are unchanged): holdF / holdB 'wplate' and 'wdome', opts.plateS (see Extra opts).

   ---- Ep01 full production, §15: the merge (Look B, P4) ----------------------------------------------------------
   Built at Look B's act 4 D2 marks (floor y 930, Sam at (780, 930) facing +1, POPW.cloud(1300, 600, .8), both at EP.S
   .93) and checked there. Exposures at 24 fps, frame numbers from the pose's start. Both hold the stack with the
   forearms under it, palms up (the hand flipped from its default side, ra -10): draw World's lapStack at act 4's base
   ((handF.x + handB.x) / 2 + 10, max(handF.y, handB.y) + 10) AFTER the figure, so it covers the near arm.
   cloud_stand_v2  4, 4, 16 (24 frames; loop false; def.seatStand)
                   Future Sam (facing -1 on the cloud) gets up with the lap stack in both arms. 0 gathers it (seated,
                   the hands either side of act 4's lap stack at (seat.x - 80, seat.y - 4), s .42), 1 rises in a crouch,
                   the face kept clear of the stack, 2 stands holding it against his chest (held). Pass opts.seat
                   (the cloud's seat): 0 sits on it and 1-2 stand ON it, the feet at the seat point (seat.x + .06 leg x
                   scale x facing, seat.y), so he rides the cloud as it sinks; pass x, y instead to stand anywhere (on
                   the floor for the slide). On the unsunk cloud (seat (1180, 525)) drawing 2's head top is y -39, off
                   the frame; at sink 1 (seat (1180, 808)) it is 244. His hands: 0 (1011, 511) / (1094, 511), 1
                   (954, 300) / (1061, 270), 2 (1018, 171) / (1139, 175) at seat (1180, 525); add the seat's dy for a
                   sunk cloud. The base moves 1062 > 1018 > 1089 in x: a small arc forward as he rises.
   stack_catch_v2  4, 2 (1s), 2 (1s), 4, 4, 4, 24 (44 frames; loop false)
                   Sam takes the falling stack. 0 arms out as if holding it already, looking up, 1 IMPACT (squash, on
                   1s), 2 the knees buckle (1s), 3 teeters back, 4 forward (the back heel up), 5 a smaller one back, 6
                   settled, buried (held): the stack (lapStack s .6, 9 items, seed 5) tops out at y 312, his head at
                   370, his face peeking at its left side. Act 4 (one item a drawing, each landing 4 frames after it
                   starts to drop) starts it on M.stack0 and holds drawing 0 before that (from M.overlap): 1 lands with
                   the first item's impact, 2 the second, 3 the third, 4 the fifth, 5 the seventh, 6 with the shoebox. Hands at (780, 930): 120-131 px apart (the s .6 stack is 120 wide) on every drawing:
                   0 (925, 576) / (803, 580), 1 (974, 656) / (843, 645), 2 (975, 684) / (846, 671), 3 (869, 556) /
                   (749, 561), 4 (1020, 606) / (900, 582), 5 (917, 567) / (796, 564), 6 (929, 573) / (808, 569).
   The overlap ("two outlines, one place"): cloud_stand_v2 2 and stack_catch_v2 0 are the same body (the same keys
   but the head: Future Sam level and serene, Sam looking up), so drawn at the same mark and facing (e.g. (780, 930),
   +1; absent: true, absentColor for the outline) they coincide; stand_v2 0 for both still works too.
   New for any pose (old poses are unchanged): def.seatStand (a pose whose standing drawings stand ON opts.seat when
   no x, y is given; the sitting ones still sit on it).

   ---- Ep01 full production, §11 3E: Sam shoves the café block (Look, E) -------------------------------------------
   Built at act 3's marks (floor y 880, Sam facing +1 at EP.S x .78 = .7254, World's appointmentBlock 230 x 160 moved by
   act 3's blockX: 355 px a push over 3 drawings on 2s, easeOut, so 197.2 px on the shove drawing, 315.6 on the next).
   push_block_v2   2, 4, 2 (1s), 2 (1s), 4, 4, 2, 8, 4, 16 (48 frames; loop false; opts.tired)
                   One push, one tile. 0 ready: a deep crouch, palms flat on the block's left face, 1 SET: sinks back
                   and down, 2 the SHOVE (on 1s; 6 frames in: start each push at its shove - 6 frames): a lunge, the
                   palms still on the face 197.2 px on, 3 the block leaves his hands (1s), 4-5 two steps after it, the
                   hands coming in just short of it, 6 ARRIVES (12 frames after the shove): the palms back on the face,
                   one tile on, 7 hold, 8 a breath, 9 hold. Drawing 7 is drawing 0 one tile on, so on a 20-frame beat
                   the next push (at the next mark) starts exactly on it; a longer gap holds 7-9.
                   The travel is in the drawings: keep the mark fixed through a push and move it on 355 px for the next
                   (def.travel = 1.5389 leg = 355 px at .7254). mark = the block's left face before the push - 246.6 px
                   (PBR 340 x .7254): act 3's 145.9, 500.9, 855.9, 1210.9. The root (info.hip) x from the mark: 23.1,
                   4.7, 173.0, 230.7, 288.3, 341.4, 390.3, 378.1, 378.1, 378.1 px.
                   The palms are aimed (ap, scale 1 from the mark) and their info is the drawn palm's centre (aX.hi
                   'palm'): info.handF / handB 100 / 104.4 px up at x = mark + 238.9 in 0-1 (the face at + 246.6),
                   + 436.1 in 2 (the face 197.2 on), + 593.9 in 6-9 (355 on). In 3-5 the hands are off it: handF
                   (538.9, 173.5), (554.7, 180.0), (552.2, 123.4) px from the mark (x on, y up); the face is at 562.2,
                   601.6 and 601.6 then, so 5 is 49 px short of it.
                   opts.tired (0 for the first push, then 1, 2, 3; def.tired): each unit leans him 3 deg further,
                   drops the head 5 deg and the hips .01 leg and adds .05 shrug, so his head is 17 px lower a push;
                   the palms stay where they are.
   push_end_v2     4, 4, 4, 12 (24 frames; loop false)
                   The last push, after push_block_v2 0-3 at the same mark (from that shove + 4 frames): the block
                   has gone over the end, so 0 he brakes, 1 catches himself short of the edge, arms out, 2 straightens
                   up, 3 stands (held), the root at mark + 341.4 px (1552.3 at act 3's mark 1210.9, the front toe at
                   1642, 98 px short of the floor's end). The pose after it (e.g. look_up) takes over at x 1552.
                   At mark 0 (145.9) his back shoe spans x 47-133: act 3's bell (x 84, s .9: 28-140) is under it.
   New for any pose (old poses are unchanged): aX.hi 'palm' (info.handX at the drawn palm's centre, wrist + .3 hand
   along the hand, instead of .6 hand along the forearm); def.tired + opts.tired (see push_block_v2).

   ---- Ep01 full production, §18 Tuesday: the box, the lift, the laces (Look B, act 5 G1 / G2 / G3) -----------------
   Built in World's wardrobe master at scale 1 (floor y 930; the box at (954.4, 640), its pair at SHOE_SPOT (960, 606.9)),
   Sam facing -1 at EP01.SAM_SCALE .93 in socks. Calm throughout: no guilt, no grin. Sheet: bible/sheets/ep01_s18_tuesday.png.
   tuesday_go_v2   4, 2, 4, 6, 2, 2, 2, 2, 2, 2, 8 in fr (8, 4, 8, 12, 4, 4, 4, 4, 4, 4, 16 frames = 72; loop false)
                   Play at WA.mark x 1520. 0 standing (= stand_v2 0, calm), 1 the eyes go to the closed box, 2 on it, a
                   breath in, 3 held: he decides (hold 3 as long as the cut needs: settle), 4-8 two steps left (the
                   near foot lands on 6, f40; the far one on 8, f48), 9 arrives, 10 the front hand on the closed lid's
                   front (953.8, 590) (held). The travel is in the drawings (def.travel 1.1835 leg = 350 px at .93): keep
                   x at 1520 through the pose; from 9 his root is on the lid mark x 1170, where the next two poses play.
                   info.handF: 8 (1075, 604) beside the box, 9 (962, 568) over the lid, 10 (953.8, 590) its front.
   lid_open_v2     2, 2, 2, 2, 8 in fr (4, 4, 4, 4, 16 = 32 frames; loop false). Play at x 1170.
                   0 fingers under the lip, 1 lifting, 2 pushed back, 3 lets go, 4 a hand on the dresser top beside
                   the box, looking in (held). World's lid is driven from the drawing: POPP._POSES.lid_open_v2.lid =
                   [0, .45, 1, 1, 1] (POPW.wardrobe {box}); info.handF on 0-2 = the lid front at that value (953.8, 591),
                   (962.4, 513.8), (987.5, 465.9); 3 (1046, 596), 4 (1072, 632).
   lift_v2         4, 2, 2, 3, 2, 2, 4, 12 in fr (8, 4, 4, 6, 4, 4, 8, 24 = 62 frames; loop false). Play at x 1170, lid 1.
                   0 leans in a touch (a hand on the dresser), 1 both hands go in, open, 2 hovering just over the pair,
                   3 CONTACT (6 frames, the first touch: the 00:26 hand-short resolved), 4 up out of the box, 5 toward
                   him, 6 cradled at his chest, 7 he looks at it, small and private (held). On 3, info.handF / handB =
                   (960, 560.9) / (978, 542.7): World's display-pair laces in the box (SHOE_SPOT + (0, -46) / (18, -64.2)).
                   The pair: World's in the box on 0-3 (contents 'shoes'); from 4 the page's (contents 'empty'), drawn at
                   info.pairHeld, its ground point (1012, 592), (960, 586), (960, 606.4), (972, 560), (1030, 550),
                   (1058, 566), (1059, 564) on 1-7, with POPW.shoes(g, x, y, k, {pose: 'display'}) at the wardrobe's
                   scale k. Between his arms: pass holdF as a function, it gets arg.pair (the same point, page px) and
                   draws in the prop layer, between the far arm and the near hand (return arg.pair: info.propF). 1-5:
                   both hands on the laces (a top grip); 6-7: the palms up under the soles.
   Draw order (POPW.wardrobe returns front(), which draws the box or the open box's front face): front() BEFORE the
   figure for hands on or over the box (tuesday_go 9-10, lid_open 0-4, lift 0 and 6-7), AFTER it for hands in the box
   (lift 1-5). Any other drawing: either.
   lace_v2         2, 2, 2, 2, 2, 2, 2 (1s), 2 (1s), 3 | 2 | the same nine | 8 in fr (4, 4, 4, 4, 4, 4, 2o, 2o, 6, 4,
                   4, 4, 4, 4, 4, 4, 2o, 2o, 6, 16 = 88 frames; loop false). Seated: opts.seat (Look B's SEAT (1380, 780),
                   floor 930), facing +1, shoes 'yellow'. The far foot's shoe (B), 0-8: reach, pinch the ends, pull them
                   snug, cross, the loop, through, THE BOW PULL (6, on 1s, f24), pulled tight (7, 1s), a pat (8, f28);
                   9 over to the near shoe (F); 10-18 the same nine (the bow pull 16 at f62, the pat 18 at f66);
                   19 the hands on his knees, a look at them (held). Hero shoes on (def.heroShoes), the hem lifted.
                   Each key carries laces {B, F}: 'loose' | 'held' | 'loop' | 'tied' (opts.shoeLaces overrides). 'held'
                   = the ends (in the bow pull, the loops) in his hands, drawn as 'tied' without the bow: the page draws
                   the two ends from info.shoeX.knot to info.handF and info.handB (both at the palms: hi 'palm'), a sag
                   while pinched, straight on the drawings in POPP._POSES.lace_v2.taut = [2, 6, 7, 12, 16, 17].
                   At SEAT: the far toe at x 1640.6 (the battered pair rests from 1658.6), the knots at (1570.3, 878.9)
                   (B) and (1453.9, 880.2) (F).
   Hero shoes (opt-in: old calls draw the same pixels). opts.shoeLaces 'tied' | 'loop' | 'loose' | 'held' or {B, F},
   or opts.heroShoes true ('tied'), or a pose with def.heroShoes: a lace shoe in yellow (or worn / scuffed) is drawn with
   World's construction, POPW.shoe {view: 'side', laces, battered, scuff} (sole line, toe cap, eyelets, per-foot laces),
   inside the figure's transform at s = HERO.s (1.07) x the kit shoe / 122, centred on the kit shoe, on its ground.
   heroShoes: false turns it off. Socks, the half-on state, absent / skip / tint drawings keep the kit shoe. Any pose,
   any scale (G1 and G3 match). info.shoeB / shoeF = World's anchors in page px: {toe, heel, ankle, collar, laces, top,
   knot, scuff}, + laceA, laceB (the two loose ends' tips) when 'loose', + laceB, loop when 'loop'.
   Hem: opts.hem (shoe units above the ankle; a number or {B, F}; false = off), else key.hem, else HERO.hem .34 when
   seated with hero shoes: the trouser stops higher and a sock band (3 ribs, the sock colour) shows under it.
   New for any pose (old poses are unchanged): aX.hi 'aim' (info.handX = the aimed point itself: wrist - ao x H);
   aX.po (an offset, in the aim's local px, from that hand's info point to info.pairHeld and holdF's arg.pair);
   a holdF function's arg.pair; def.heroShoes, opts.shoeLaces / heroShoes / hem, key.laces, key.hem.

   ---- Ep01 v2 fix round, §19 (frames on the locked 11154-frame clock; act spans unchanged) -------------------------
   1 look_up_v2 (NEW; act 3F, Look): Sam's own look up at the giant month. The guard's look_up (hands behind the back)
                   read as tied up on Sam. Play at the same x / scale / facing / shoes as before, t - T.month (6640):
                   3, 2, 2, 3, 10, 3, 12 in fr (6, 4, 4, 6, 20, 6, 24 = 70 frames; loop false; the last drawing holds).
                   0 = push_end_v2 3's stance (chin down, 'meh'), 1 the eyes go up, 2 the chin comes up, 3 all the way
                   up, a touch past ('o'), 4 takes it in (held, 'notice'), 5 a breath in, 6 out, small under it ('blank',
                   held). Both arms hang loose at his sides throughout (aF 'front', aB 'back', relax).
   2 A2 phone and chores (act 4, Look B; no call change: the kit fix reaches the page as it stands).
                   phone_v2 4: fol .3 (the follow-through from 2-3 dragged the near sleeve off the elbow: the clip at
                   6895, 04:47.3). wedged_v2 9-13 (WH4): the phone hand held out, clear of his chest (aF PHN(.52, .34,
                   -40), was PHN(.26, .12, -70)); the stomach hand a touch in (aB h [.20, .50], was [.25, .47]); 9's
                   open hand h [.22, .48] (was [.27, .45]). Frames touched in act 4: phone_v2 4 (6880-6888, 6892-) and
                   wedged_v2 9-13 (7039-7199). Every other pose and drawing: the same pixels.
   3 think_v2 front turn (act 1, EP01.html, Look; no call change). The cause was think_v2's own arms, not brushoff:
                   with his head to camera the near (screen-left) arm's upper sleeve is repainted over the vest
                   (front-facing sleeves, above) and its forearm went behind him, so 6-15 read as an empty sleeve stump;
                   16 and 19-20 hung the near arm straight down across the vest. Now: BEHIND2.aF x .12 (was -.18; 6-14)
                   and 15's aF x .10 (was -.20): the forearm shows, going round behind the hip. 16 aF x .16 (was .04),
                   19 .22 (was .06), 20 .24 (was .03): the arm hangs beside the vest. 17-18 (the hem, the tug): aF h
                   [.04, .62] / [.04, .64] (was [.16, .66] / [.16, .74]): the fist on the hem, not hanging out past it.
                   Act 1 frames touched: 488-575 (21-22 change by follow-through only); 0-487 the same pixels.
   4 shoe_on_v3 5 (the stomp, act 1 frames 748-749): pair '' (was 'B'). The newly shod foot stamped down in front of
                   the waiting shoe; the floor pair now goes one drawing earlier (B is half on at 6, as before).
                   Undone by the v2.1 patch (item 2 there): that left one shoe on screen at 748-749.
   5 polish_v2 (NEW, the guard; act 3C, Look): the café's attendant polishes the 6% bell for customers who don't come.
                   16 drawings on 2s: 0-12 and 15 fr 1 (2 frames each), 13 fr 4 (8), 14 fr 3 (6) = 42 frames, loop. 0-3 one circle of the near glove on the dome (it goes round about (1397, 671),
                   radius ~9 px, at the mark below), three times (0-11), the far glove steadying it; 12 the head comes round
                   (the front smear), 13 a hopeful glance off behind him, toward camera right (head.flip, held 8 frames),
                   14 no one ('wistful', 6), 15 back round (smear), and 0 again. Wordless, no props: the glove is the cloth.
                   Staging it was built for: (1492, 770), facing -1, scale EP.S x .75 (.6975, ~208 px tall); the bell
                   POPW.counterBell(1385, 700, .8). At EP.S x .62 the dome is at his shoulder and he has to reach up and out:
                   use .75. His front edge stays right of x 1452 (the bell's base ends at 1434.5) and nothing reaches left of
                   the dome. The keys carry their own aim points (ap = aimF (1400, 668), aimB (1372, 676) at that mark), so
                   the call needs no aims; opts.aimF / aimB move the gloves. info.handF / handB at 0: (1388.6, 678.6) /
                   (1409.3, 669.4) (the far glove stops at its reach). polish_rub_v2 = drawings 0-3 alone (loop, 8 frames),
                   to space the glances out (play it between runs of polish_v2).
                   NEW for any pose: head.flip true = the profile head mirrored about the neck, a look back over the near
                   shoulder (head.tilt keeps its sense, + = chin down; head.fx shifts it along the new look, head heights).
                   Old keys have no flip: the same pixels.
   6 P7, the guard's ending (act 5, Look B; NEW poses, nothing old changes). All facing -1, built on GD (guard_stand 0).
     finger_rule_v2  E8, "please do not touch": 2, 1, 1, 1, 16, 1, 1, 1, 4 in fr (4, 2, 2, 2, 32, 2, 2, 2, 8 = 56 frames;
                   loop false). 0 = guard_stand 0; 1 the near hand comes round from behind his back; 2 up, most of the way
                   (the slow-in); 3 THE RULE: forefinger up, out in front of his face (local frame 8: start the pose 8
                   frames before the word, 10054 for 10062); 4 held (32 frames: the finger is up 34 frames, 1.42 s);
                   5-6 eased down; 7 behind his back; 8 = guard_stand 0 (held). The hat stays at opts.hatTilt (5).
     hat_fix_v3    F2: hat_fix_v2 from the kepi at 5 deg: 2, 1o, 1o, 2, 1o, 2, 4 in fr (4, 2o, 2o, 4, 2o, 4, 8 = 26 frames;
                   1s on 1, 2, 4). 0 = guard_stand 0 at hatTilt 5 (no pop from the cut), 1 the hand snaps up, 2 tug past
                   straight (-3), 3 it rocks back (1.5), 4 tug 2 (-1), 5 lets go (0, 'proud'), 6 straight (held). Do not pass
                   opts.hatTilt (it overrides the keys). follow true shows the kepi lag as he lets go.
     look_vacancy_v2  after hat_fix_v3: 2, 3, 3, 12 in fr (4, 6, 6, 24 = 40; loop false). 0 his eyes go to the empty
                   cushion ('deadpan'), 1 it sinks in ('wistful'), 2 the proud chest goes out of him (lean 3, shoulders
                   down .1, the head a touch forward), 3 held: a lonely caretaker, still, dry-eyed. Its last drawing (3) is
                   reached 16 frames in; for a hold that must not move, pass drawing: 3 and no t (opts.t drives the blink).
   7 P6, the street (act 5 F1, Look B; NEW poses, nothing old changes). Sam only (the sole points are his), facing +1.
     stroll_v2     an easy Tuesday walk in the new shoes, in place: 12 drawings on 2s (fr 1 each: 24 frames, loop), 6 a step
                   (a step every 12 frames). stride .11 leg: POPP.stride('sam', 'stroll_v2', EP.S) = 32.53 place px a
                   drawing (the old stroll: .2, 8 drawings, a step every 8 frames). 0 leg F's heel strike (toe up), 1 down,
                   2-4 flat (3 passing, 4 up), 5 the heel peels up, 6 on the toe (leg B's heel strike), 7 off the toe, 8-11
                   the swing (9 passing: the toe .07 leg up); leg B is leg F six drawings on. With the ground moving one
                   stride a drawing every planted foot stays planted: heel strike, flat and heel-up drawings pivot on the
                   hero sole's heel corner and toe (the old walk's back toe sank below the ground line). The hands swing a
                   drawing behind the legs, the near hand (aB) with leg F. info.toeF = the toe tip of leg F (the far leg,
                   his left: the scuffed shoe) on every drawing; follow, scuff and shoes do not move it.
     toe_catch_v2  the first scuff: 25 drawings on 2s (50 frames, loop false) at the same stride, from stroll_v2's drawing 0
                   back into it. 0-9 = stroll_v2 0-9. 10 THE CATCH: leg F swings through low and its toe stubs the lip
                   (put World's lip under drawing 10's info.toeF: it is 8 px up at scale 1, inside the 9-place-px raised
                   edge). 11 the hitch: the toe held at the lip (exactly one stride back: it travels with the pavement),
                   the heel kicked up, the knee going on, the hips pitched forward, the hands flicked open ('o'). 12 free,
                   the foot up over the lip. 13 it lands a drawing late (a flat heel strike). 14 the other foot leaves.
                   15-24 = stroll_v2 2-11, then stroll_v2 from 0 (the catch costs one drawing). For F1, with d = drawings
                   since B.s19 and c0 = d(B.toe) - 10: d < c0: stroll_v2 drawing (d - c0) mod 12; c0 <= d < c0 + 25:
                   toe_catch_v2 drawing d - c0; after: stroll_v2 drawing (d - c0 - 25) mod 12. Scroll d x stride all along.

   ---- Ep01 v2.1 patch (the author's notes; act 1 is EP01.html, Look) ------------------------------------------------
   1 think_v2 19 (act 1 frames 554-557, the turn back toward profile): aF h [.22, .93] r 5 (was [.22, .90] r 6). The
                   near (screen-left) elbow bent enough to turn the rolled cuff into a wide round flare standing off the
                   arm for 2 drawings; now the sleeve and its squared cuff follow the arm, as on 18 and 20.
   2 shoe_on_v3 2-5, the shoe count (act 1 frames 734-749; 720-733 and the resting pair before them unchanged). On
                   screen there were two brown shoes on every drawing except the stomp, but the far shoe left alone on
                   the pair's spot read as the whole pair, so 740-747 looked like three. Now: 2 (toe in) the near foot
                   draws its shoe out of the pair, forward and nearer (lF (-.74, .03), was (-.862, -.008)); lB -.34 (was
                   -.36). 3-5 the standing sock foot at -.32 (was -.38), so from 740 the waiting shoe sits alone with
                   floor around it. 5 (the stomp) pair 'B' again (undoes §19 item 4, which left one shoe on screen at
                   748-749): the shod near foot lands in front of the waiting shoe, whose heel shows behind it. Count:
                   2 on every drawing (720-733 the pair; 734-749 one on or in the near foot plus the waiting shoe; then
                   both on his feet). POPP.feetAt follows the keys (d2-5 pair 'B').
   3 hero shoes: a scuff of 'smudge' (opts.scuff 'smudge') reaches POPW.shoe as o.scuff 'smudge' (World's opt-in
                   grey-brown smudge; Look B's F1). Any other scuff still passes true, and leg B still gets scuff 0;
                   the kit's own shoe (absent, skip and tint drawings) treats 'smudge' as scuff 1.
   Changed renders (v2all, both facings, socks and battered): think_v2 19-21 and shoe_on_v3 2-7 (think_v2 20-21 and
   shoe_on_v3 6-7 by follow-through only). Act 1 frames touched: 554-569 and 734-755; every other frame, 0-487
   included, the same pixels. Every other pose unchanged (allposes, the strip, the pop-test frames). Acts 2-4 hashed:
   the same pixels. Act 5 differs only at 10932-10961 (F1 after the catch, where its page passes scuff 'smudge'):
   World's smudge on the toe cap, the intended change; every other act 5 frame the same pixels.

   ---- How it is built ------------------------------------------------------------------
   Skeleton: pelvis root + spine (lean, arch, tilts, turn 0 = 3/4 front .. 1 = profile),
   two-bone IK for arms (hand targets in arm-length units from the shoulder, or in table space:
   tb = [forward, up] arm lengths from the table edge; at: 'mouth' | 'chin') and legs (foot targets
   in leg lengths). Limbs are noodles: a rounded centre line, resampled by arc length, skinned with
   a width profile. Clothes are silhouette: sleeves/trousers are wider noodles over the limb, tops
   are spine-lofted outlines (cardigan, boiler suit, knit jumper with sleeves past the hands, track
   top, shirt, hoodie). Line only on faces, hands, shoes, folds, hems, seams; big fills have none.
   Heads: profile, or a front head for 'look' (one squashed smear drawing in between).
   Motion: poses are lists of key drawings (frame-by-frame, a key may hold for fr frames), with
   smear drawings (stretched limb + ribbon + speed lines), squash/stretch (sq), air, burst lines
   and overshoot keys.
   ===================================================================================== */
(function (W) {
  'use strict';

  // ------------------------------------------------------------------ basics
  const TAU = Math.PI * 2, D2R = Math.PI / 180;
  const INK = '#16121a';
  const PAL = {
    ink: INK, white: '#ffffff', cream: '#fff1d6', yellow: '#ffe27a', pink: '#ff9ac3',
    bubble: '#ff7fb6', violet: '#9263d1', lilac: '#c6a2f5', tomato: '#f8483a',
    tangerine: '#f8862f', olive: '#717f1c', darkolive: '#3d4613', bottle: '#14704a',
    sky: '#7fd0ff', brown: '#7b4126', gold: '#f5b50f', sun: '#ffd21f', potato: '#f0a531'
  };
  const add = (a, b) => [a[0] + b[0], a[1] + b[1]], sub = (a, b) => [a[0] - b[0], a[1] - b[1]];
  const mul = (a, s) => [a[0] * s, a[1] * s], len = a => Math.hypot(a[0], a[1]);
  const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1]);
  const lerp = (a, b, t) => a + (b - a) * t, lerp2 = (a, b, t) => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t];
  const norm = a => { const l = Math.hypot(a[0], a[1]) || 1e-9; return [a[0] / l, a[1] / l]; };
  const rot = (a, r) => { const c = Math.cos(r), s = Math.sin(r); return [a[0] * c - a[1] * s, a[0] * s + a[1] * c]; };
  const perp = a => [-a[1], a[0]];
  const clamp = (x, a, b) => Math.max(a, Math.min(b, x));
  const dot = (a, b) => a[0] * b[0] + a[1] * b[1];
  const quad = (a, b, c, t) => { const u = 1 - t; return [u * u * a[0] + 2 * u * t * b[0] + t * t * c[0], u * u * a[1] + 2 * u * t * b[1] + t * t * c[1]]; };
  function mulberry32(a) { return function () { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
  function isObj(x) { return x && typeof x === 'object' && !Array.isArray(x); }
  function merge(a, b) {
    if (!isObj(b)) return b === undefined ? a : b;
    const o = Object.assign({}, isObj(a) ? a : {});
    for (const k in b) o[k] = isObj(b[k]) && isObj(o[k]) ? merge(o[k], b[k]) : b[k];
    return o;
  }

  // ------------------------------------------------------------------ path helpers
  // Closed smooth shape through points; a point [x, y, 1] is a corner.
  function blob(pts, path, tension) {
    path = path || new Path2D(); const n = pts.length, k = (tension == null ? 1 : tension) / 6;
    path.moveTo(pts[0][0], pts[0][1]);
    for (let i = 0; i < n; i++) {
      const p0 = pts[(i - 1 + n) % n], p1 = pts[i], p2 = pts[(i + 1) % n], p3 = pts[(i + 2) % n];
      const c1 = p1[2] ? p1 : [p1[0] + (p2[0] - p0[0]) * k, p1[1] + (p2[1] - p0[1]) * k];
      const c2 = p2[2] ? p2 : [p2[0] - (p3[0] - p1[0]) * k, p2[1] - (p3[1] - p1[1]) * k];
      path.bezierCurveTo(c1[0], c1[1], c2[0], c2[1], p2[0], p2[1]);
    }
    path.closePath(); return path;
  }
  // Open smooth curve through points.
  function curve(pts, path, tension) {
    path = path || new Path2D(); const n = pts.length, k = (tension == null ? 1 : tension) / 6;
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
  function poly(pts, close, path) {
    path = path || new Path2D(); path.moveTo(pts[0][0], pts[0][1]);
    for (let i = 1; i < pts.length; i++) path.lineTo(pts[i][0], pts[i][1]);
    if (close) path.closePath(); return path;
  }
  function ell(x, y, rx, ry, r, path) {
    path = path || new Path2D(); r = r || 0; rx = Math.abs(rx); ry = Math.abs(ry);
    path.moveTo(x + Math.cos(r) * rx, y + Math.sin(r) * rx); path.ellipse(x, y, rx, ry, r, 0, TAU); path.closePath(); return path;
  }
  const circ = (x, y, r, path) => ell(x, y, r, r, 0, path);
  function capsule(a, b, ra, rb, path) {
    path = path || new Path2D();
    const d = sub(b, a), L = len(d) || 1e-6, an = Math.atan2(d[1], d[0]);
    const s = Math.asin(clamp((ra - rb) / L, -0.99, 0.99));
    const a0 = an + Math.PI / 2 - s, a1 = an + 3 * Math.PI / 2 + s;
    path.moveTo(a[0] + Math.cos(a0) * ra, a[1] + Math.sin(a0) * ra);
    path.arc(a[0], a[1], ra, a0, a1);
    path.arc(b[0], b[1], rb, an - Math.PI / 2 + s, an + Math.PI / 2 - s);
    path.closePath(); return path;
  }
  function seg(a, b, path) { path = path || new Path2D(); path.moveTo(a[0], a[1]); path.lineTo(b[0], b[1]); return path; }
  function arcP(x, y, r, a0, a1, ccw, path) { path = path || new Path2D(); path.moveTo(x + Math.cos(a0) * r, y + Math.sin(a0) * r); path.arc(x, y, r, a0, a1, ccw); return path; }
  const S_ = (pts, k, o) => pts.map(p => [(o ? o[0] : 0) + p[0] * k, (o ? o[1] : 0) + p[1] * k, p[2]]);
  function signedArea(pts) { let a = 0; for (let i = 0; i < pts.length; i++) { const p = pts[i], q = pts[(i + 1) % pts.length]; a += p[0] * q[1] - q[0] * p[1]; } return a / 2; }

  // smooth width profile from keys [[u, w], ...]
  function wkeys(keys) {
    return u => {
      if (u <= keys[0][0]) return keys[0][1];
      for (let i = 1; i < keys.length; i++) if (u <= keys[i][0]) {
        const a = keys[i - 1], b = keys[i], t = (u - a[0]) / ((b[0] - a[0]) || 1e-6), s = t * t * (3 - 2 * t);
        return a[1] + (b[1] - a[1]) * s;
      }
      return keys[keys.length - 1][1];
    };
  }

  // ------------------------------------------------------------------ noodles (limbs)
  function ik(S, E, l1, l2, bend) {
    const d = sub(E, S); let c = len(d);
    const dh = c > 1e-6 ? mul(d, 1 / c) : [0, 1];
    const n = [dh[1], -dh[0]];
    if (c >= l1 + l2 - 0.5) return lerp2(S, E, l1 / (l1 + l2));
    c = Math.max(c, Math.abs(l1 - l2) + 1);
    const A = Math.acos(clamp((l1 * l1 + c * c - l2 * l2) / (2 * l1 * c), -1, 1));
    return add(S, add(mul(dh, l1 * Math.cos(A)), mul(n, (bend || 1) * l1 * Math.sin(A))));
  }
  // centre line S→K→E with the joint rounded (round 0 = sharp, 1 = one smooth curve);
  // curl bows the whole limb sideways (fraction of the chord length).
  function noodle(S, K, E, round, curl, N) {
    N = N || 40;
    const dSK = dist(S, K), dKE = dist(K, E);
    const r = clamp(round == null ? 0.7 : round, 0.02, 1) * Math.min(dSK, dKE);
    const P1 = add(K, mul(norm(sub(S, K)), r)), P2 = add(K, mul(norm(sub(E, K)), r));
    const raw = [];
    for (let i = 0; i < 16; i++) raw.push(lerp2(S, P1, i / 16));
    for (let i = 0; i < 20; i++) raw.push(quad(P1, K, P2, i / 20));
    for (let i = 0; i <= 16; i++) raw.push(lerp2(P2, E, i / 16));
    if (curl) {
      const ch = sub(E, S), L2 = dot(ch, ch) || 1, nn = perp(norm(ch)), Lc = Math.sqrt(L2);
      for (const p of raw) { const t = clamp(dot(sub(p, S), ch) / L2, 0, 1), o = curl * Lc * Math.sin(Math.PI * t); p[0] += nn[0] * o; p[1] += nn[1] * o; }
    }
    const cum = [0];
    for (let i = 1; i < raw.length; i++) cum.push(cum[i - 1] + dist(raw[i - 1], raw[i]));
    const total = cum[cum.length - 1] || 1e-6, pts = []; let j = 0;
    for (let k = 0; k < N; k++) {
      const d = total * k / (N - 1);
      while (j < raw.length - 2 && cum[j + 1] < d) j++;
      const sl = (cum[j + 1] - cum[j]) || 1e-6;
      pts.push(lerp2(raw[j], raw[j + 1], clamp((d - cum[j]) / sl, 0, 1)));
    }
    const tan = pts.map((p, i) => norm(sub(pts[Math.min(N - 1, i + 1)], pts[Math.max(0, i - 1)])));
    const bendAng = Math.abs(Math.atan2(sub(K, S)[0] * sub(E, K)[1] - sub(K, S)[1] * sub(E, K)[0], dot(sub(K, S), sub(E, K))));
    return { pts, tan, len: total, S, K, E, N, bend: bendAng };
  }
  function nAt(nd, u) {
    const f = clamp(u, 0, 1) * (nd.N - 1), i = Math.min(nd.N - 2, Math.floor(f)), t = f - i;
    return { p: lerp2(nd.pts[i], nd.pts[i + 1], t), t: norm(lerp2(nd.tan[i], nd.tan[i + 1], t)) };
  }
  // skin a noodle between u0..u1 with width fn wf(u); caps 'round' | 'flat'
  function skin(nd, wf, u0, u1, capS, capE, ext) {
    u0 = u0 == null ? 0 : u0; u1 = u1 == null ? 1 : u1;
    const M = Math.max(6, Math.round((u1 - u0) * (nd.N - 1)) + 2);
    const C = [], Wd = [], Ls = [], Rs = [], Tn = [];
    for (let k = 0; k < M; k++) {
      const u = u0 + (u1 - u0) * k / (M - 1), s = nAt(nd, u), w = wf(u) / 2, n = [-s.t[1], s.t[0]];
      let p = s.p;
      if (ext && k === M - 1) p = add(p, mul(s.t, ext));
      C.push(p); Wd.push(w); Tn.push(s.t);
      Ls.push([p[0] + n[0] * w, p[1] + n[1] * w]); Rs.push([p[0] - n[0] * w, p[1] - n[1] * w]);
    }
    const filt = arr => {
      const out = [arr[0]];
      for (let k = 1; k < arr.length; k++) {
        const prev = out[out.length - 1], st = sub(arr[k], prev);
        if (dot(st, Tn[k]) > -0.01 || k === arr.length - 1) out.push(arr[k]);
      }
      return out;
    };
    const Lf = filt(Ls), Rf = filt(Rs);
    const ring = Lf.concat(Rf.slice().reverse());
    const path = new Path2D();
    poly(ring, true, path);
    const ccw = signedArea(ring) < 0;
    const disc = (c, r) => { path.moveTo(c[0] + r, c[1]); path.arc(c[0], c[1], r, 0, TAU, ccw); path.closePath(); };
    if (capS !== 'flat') disc(C[0], Wd[0]);
    if (capE === 'round') disc(C[M - 1], Wd[M - 1]);
    if (nd.bend > 0.7) for (let k = Math.floor(M * 0.3); k < Math.ceil(M * 0.7); k++) disc(C[k], Wd[k] * 0.98);
    return { path, C, W: Wd, L: Ls, R: Rs, T: Tn };
  }
  // a line along one side of a skinned noodle ('L' or 'R'), u range inside [0,1] of that skin
  function edge(sk, side, a, b, inset) {
    const arr = side === 'L' ? sk.L : sk.R, M = arr.length, i0 = Math.round(a * (M - 1)), i1 = Math.round(b * (M - 1));
    const pts = [];
    for (let i = i0; i <= i1; i++) {
      const c = sk.C[i], p = arr[i];
      pts.push(inset ? lerp2(p, c, inset / Math.max(1, sk.W[i])) : p);
    }
    return pts.length > 1 ? curve(pts) : null;
  }
  // a line across a skinned noodle at fraction a (0..1 of the skin), from side to side
  function across(sk, a, bow) {
    const M = sk.C.length, i = clamp(Math.round(a * (M - 1)), 0, M - 1);
    const l = sk.L[i], r = sk.R[i], m = add(lerp2(l, r, 0.5), mul(sk.T[i], bow || 0));
    return curve([l, m, r]);
  }
  function sideToward(sk, target) {
    const i = Math.floor(sk.C.length / 2), c = sk.C[i];
    return dot(sub(sk.L[i], c), sub(target, c)) > 0 ? 'L' : 'R';
  }

  // ------------------------------------------------------------------ painter (fills, line, absence)
  let SCR = null;
  // Ep01 (info.extents): the drawn silhouette's left and right edge on each horizontal line (device px), props left
  // out: the shapes the painter recorded, filled into a 1 px strip at each y. -> {name: {y, x0, x1}} (null if empty)
  let EXC = null;
  function bodyExtents(rec, lines, W) {
    if (!EXC || EXC.width !== W) { EXC = (typeof OffscreenCanvas !== 'undefined') ? new OffscreenCanvas(W, 1) : Object.assign(document.createElement('canvas'), { width: W, height: 1 }); EXC._ctx = EXC.getContext('2d', { willReadFrequently: true }); }
    const x = EXC._ctx, out = {};
    for (const k of Object.keys(lines)) {
      const y = lines[k];
      x.setTransform(1, 0, 0, 1, 0, 0); x.clearRect(0, 0, W, 1); x.fillStyle = '#000';
      for (const [T, ps] of rec) { x.setTransform(new DOMMatrix().translate(0, .5 - y).multiply(T)); for (const q of [].concat(ps)) if (q) x.fill(q); }
      const d = x.getImageData(0, 0, W, 1).data; let a = -1, b = -1;
      for (let i = 0; i < W; i++) if (d[i * 4 + 3] > 127) { if (a < 0) a = i; b = i + 1; }
      out[k] = a < 0 ? null : { y: Math.round(y * 10) / 10, x0: a, x1: b };
    }
    return out;
  }
  function scratch(w, h) {
    if (!SCR || SCR.width !== w || SCR.height !== h) {
      SCR = (typeof OffscreenCanvas !== 'undefined') ? new OffscreenCanvas(w, h) : Object.assign(document.createElement('canvas'), { width: w, height: h });
      SCR._ctx = SCR.getContext('2d');
    }
    return SCR;
  }
  function Painter(g, lw, absent, acol, layer, afill) {
    this.g = g; this.lw = lw; this.ab = absent; this.acol = pc(acol || '#fff'); this.afill = afill ? pc(afill) : null;
    this.on = false; this.dirty = false; this.layer = layer || 'all'; this.skip = false; this.part = ''; this.armTop = false; this.tint = null;
    // 'all but X': the solid parts are queued and painted after every outline, so outlines stay one clean union
    this.defer = !!(absent && absent.except); this.deferring = false; this.queue = []; this.extra = {};
  }
  // back: the part is behind the body plane; arm: an arm/hand in front of the body plane
  Painter.prototype.set = function (part, back, arm) {
    const on = this.ab === true || !!(this.ab && this.ab.has(part));
    this.deferring = !on && this.defer;
    if (!on && !this.deferring && this.dirty) this.flush();
    this.part = part; this.on = on;
    const L = this.layer;
    this.skip = L === 'table' ? !this.armTop : L === 'all' ? false : L === 'back' ? !back : L === 'front' ? !!back : L === 'body' ? (!!back || !!arm) : L === 'arms' ? !arm : false;
  };
  Painter.prototype._q = function (m, args) {
    const T = this.g.getTransform(), a = Array.prototype.slice.call(args);
    this.queue.push(() => { this.g.save(); this.g.setTransform(T); this.on = false; this.deferring = false; this.skip = false; this[m].apply(this, a); this.g.restore(); });
  };
  Painter.prototype.end = function () { this.flush(); const q = this.queue; this.queue = []; for (const f of q) f(); };
  Painter.prototype.A = function () {
    const c = scratch(this.g.canvas.width, this.g.canvas.height), x = c._ctx;
    if (!this.dirty) { x.setTransform(1, 0, 0, 1, 0, 0); x.clearRect(0, 0, c.width, c.height); }
    x.setTransform(this.g.getTransform()); this.dirty = true; x.lineJoin = 'round'; x.lineCap = 'round';
    return x;
  };
  Painter.prototype.flush = function () {
    if (!this.dirty) return;
    const g = this.g, c = scratch(g.canvas.width, g.canvas.height);
    g.save(); g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1; g.globalCompositeOperation = 'source-over'; g.drawImage(c, 0, 0); g.restore();
    this.dirty = false;
  };
  // filled shape(s), drawn as a union. ol = outline weight (0 = none).
  Painter.prototype.shape = function (paths, col, ol) {
    if (this.skip || !paths) return;
    if (this.rec && this.part !== 'prop') this.rec.push([this.g.getTransform(), paths]);   // Ep01: info.extents
    col = pc(col);
    if (this.tint) col = this.tint.fill(col);
    if (this.deferring) return this._q('shape', arguments);
    if (!Array.isArray(paths)) paths = [paths];
    paths = paths.filter(Boolean);
    if (this.on) {
      const x = this.A();
      x.globalCompositeOperation = 'destination-out'; x.fillStyle = '#000'; for (const p of paths) x.fill(p);
      x.globalCompositeOperation = 'source-over'; x.strokeStyle = this.acol; x.lineWidth = this.lw * 2; for (const p of paths) x.stroke(p);
      if (this.afill) { x.globalCompositeOperation = 'source-over'; x.fillStyle = this.afill; for (const p of paths) x.fill(p); }
      else { x.globalCompositeOperation = 'destination-out'; for (const p of paths) x.fill(p); }
      x.globalCompositeOperation = 'source-over';
      return;
    }
    const g = this.g;
    if (ol) { g.strokeStyle = this.tint ? this.tint.line(this.part) : INK; g.lineWidth = this.lw * 2 * ol; g.lineJoin = 'round'; for (const p of paths) g.stroke(p); }
    g.fillStyle = col; for (const p of paths) g.fill(p);
  };
  // an ink line (detail). w = weight multiplier.
  Painter.prototype.line = function (path, w, col) {
    if (this.skip || !path) return;
    col = pc(col);
    if (this.deferring) return this._q('line', arguments);
    const x = this.on ? this.A() : this.g;
    x.strokeStyle = this.on ? this.acol : this.tint ? (col ? this.tint.fill(col) : this.tint.line(this.part)) : (col || INK); x.lineWidth = this.lw * (w || 1); x.lineCap = 'round'; x.lineJoin = 'round';
    x.stroke(path);
  };
  // a solid ink-coloured mass (hair, sunglasses, heels): outline when absent
  Painter.prototype.ink = function (paths, col) { this.shape(paths, col || INK, 0); };
  // white sheen dash; skipped when absent
  Painter.prototype.hl = function (path, w, col) {
    if (this.skip || this.on || !path) return;
    if (this.deferring) return this._q('hl', arguments);
    const g = this.g; g.strokeStyle = pc(col || 'rgba(255,255,255,0.95)'); g.lineWidth = this.lw * (w || 1.2); g.lineCap = 'round'; g.stroke(path);
  };
  // small solid dot (eyes, buttons)
  Painter.prototype.dot = function (x, y, r, col) {
    if (this.skip) return;
    if (this.deferring) return this._q('dot', arguments);
    const p = circ(x, y, r);
    if (this.on) { const a = this.A(); a.fillStyle = this.acol; a.fill(p); return; }
    this.g.fillStyle = this.tint ? (col ? this.tint.fill(pc(col)) : this.tint.line(this.part)) : pc(col || INK); this.g.fill(p);
  };
  // fill that is simply skipped when absent (pattern prints)
  Painter.prototype.deco = function (fn) { if (this.skip || this.on) return; if (this.deferring) return this._q('deco', arguments); fn(this.g); };

  // ------------------------------------------------------------------ the cast
  const CAST = {
    // "you": the lanky one. Bucket hat, oversized cardigan, cropped wide black trousers, white socks, big loafers.
    dex: {
      id: 'dex', name: 'Dex', role: 'you', seed: 3, expr: 'smug',
      head: 64, neck: 30, neckW: 25, torso: 178, leg: 352, arm: 306, ankle: 26, hipW: 24, shW: 44, hand: 72, shoe: 112,
      body: { hip: 44, waist: 36, chest: 46, sh: 50, belly: 0, bust: 0 },
      legW: { thigh: 46, knee: 30, calf: 34, ankle: 20 }, armW: { up: 37, el: 27, fo: 29, wr: 22 },
      skin: '#b4673a', face: { nose: 'long', ear: 1, brow: 1 },
      hair: { type: 'curls', color: INK },
      hat: { type: 'bucket', color: PAL.tomato },
      top: { type: 'cardigan', color: PAL.violet, inner: PAL.cream, sleeve: .97, ease: 30, hem: -.24, buttons: '#ffffff', pocket: 1 },
      bottom: { type: 'wide', color: INK, w: [86, 78, 96], crop: .8, cuff: 1, lines: '#ffffff' },
      socks: { color: '#ffffff', h: .34 },
      shoes: { type: 'loafer', color: INK, sole: INK },
      acc: {},
      over: { stand: { aF: { s: 'pocket', h: [.10, .62], b: 1, r: 0 } } }
    },
    // Grandma: tiny and round, huge round glasses, white bun, cardigan, slippers.
    rosa: {
      id: 'rosa', name: 'Rosa', role: 'grandma', seed: 71, expr: 'smile',
      head: 62, neck: 8, neckW: 24, torso: 126, leg: 168, arm: 178, ankle: 18, hipW: 22, shW: 40, hand: 56, shoe: 78,
      body: { hip: 58, waist: 62, chest: 58, sh: 46, belly: 22, bust: 12 },
      legW: { thigh: 36, knee: 24, calf: 27, ankle: 16 }, armW: { up: 27, el: 22, fo: 23, wr: 17 },
      skin: '#ff9cb6', face: { nose: 'button', ear: 1, brow: 1, cheek: '#ff6f9a', fw: 1.08 },
      hair: { type: 'bun', color: '#ffffff' },
      top: { type: 'cardigan', color: PAL.olive, inner: PAL.tomato, sleeve: .9, ease: 12, hem: -.1, buttons: PAL.cream, pocket: 1 },
      bottom: { type: 'skirt', color: PAL.tomato, hem: .6 },
      shoes: { type: 'slipper', color: PAL.lilac, fluff: '#ffffff' },
      acc: { glasses: 'huge' },
      over: { stand: { root: [0, -.95], lean: -7, ptilt: -3, tilt: 7, head: { tilt: -18, dx: .03 }, expr: 'smug', lB: { f: [-.26, 0], a: -14 }, lF: { f: [.30, 0], a: 16 }, aB: { h: [-.14, .50], s: 'fist', b: -1, r: -30, z: 'back' }, aF: { h: [.30, -.30], s: 'point', b: -1, r: -84 } } }
    },
    // Uncle Mo (round 1's Femi): leaf-print shirt, cream trousers, moustache, glasses, socks and sandals.
    mo: {
      id: 'mo', name: 'Uncle Mo', role: 'the uncle', seed: 41, expr: 'smile',
      head: 66, neck: 14, neckW: 30, torso: 184, leg: 282, arm: 262, ankle: 22, hipW: 26, shW: 50, hand: 70, shoe: 92,
      body: { hip: 52, waist: 56, chest: 54, sh: 52, belly: 30 },
      legW: { thigh: 46, knee: 32, calf: 34, ankle: 22 }, armW: { up: 36, el: 29, fo: 31, wr: 24 },
      skin: '#a35a32', face: { nose: 'big', ear: 1, brow: 2, tache: 1 },
      hair: { type: 'bald', color: INK },
      top: { type: 'shirt', color: PAL.bottle, print: '#ffffff', sleeve: 0.4, ease: 18 },
      bottom: { type: 'wide', color: PAL.cream, w: [88, 74, 78], cuff: 0, belt: INK },
      socks: { color: '#ffffff', h: 0.14 },
      shoes: { type: 'sandal', color: INK, sock: '#ffffff' },
      acc: { glasses: 'round' },
      over: { stand: { root: [-.02, -.96], lean: -7, arch: .1, ptilt: 4, tilt: -3, head: { tilt: -4, dx: .1 }, lB: { f: [-.26, 0], a: -10 }, lF: { f: [.24, 0], a: 10 }, aF: { h: [.24, .52], s: 'relax', b: 1, r: 70 }, aB: { h: [-.20, .80], s: 'relax', b: -1, r: 10 } } }
    },
    // Lena: big round afro puff, boiler suit with rolled sleeves, chunky trainers, gold hoops.
    lena: {
      id: 'lena', name: 'Lena', role: 'the auntie', seed: 23, expr: 'cool',
      head: 58, neck: 34, neckW: 21, torso: 168, leg: 332, arm: 282, ankle: 24, hipW: 24, shW: 44, hand: 66, shoe: 100,
      body: { hip: 48, waist: 38, chest: 44, sh: 46, bust: 6 },
      legW: { thigh: 50, knee: 28, calf: 33, ankle: 17 }, armW: { up: 29, el: 22, fo: 24, wr: 17 },
      skin: '#5e2f1c', face: { nose: 'pointy', ear: 1, brow: 1, lash: 1 },
      hair: { type: 'afro', color: INK },
      top: { type: 'boiler', color: PAL.bubble, sleeve: .46, roll: 1, ease: 18 },
      bottom: { type: 'wide', color: PAL.bubble, w: [76, 66, 72], crop: .93, cuff: 1 },
      socks: { color: PAL.tomato, h: .2 },
      shoes: { type: 'chunky', color: '#ffffff', sole: '#ffffff', stripe: PAL.violet },
      acc: { hoops: PAL.gold },
      over: { stand: { ptilt: 12, tilt: -8, lean: -4, head: { tilt: -12 } } }
    },
    // Pip, the kid: hand-knit jumper with sleeves past the hands, bobble hat, shorts, big wellies.
    pip: {
      id: 'pip', name: 'Pip', role: 'the kid', seed: 11, expr: 'blank',
      head: 62, neck: 12, neckW: 20, torso: 116, leg: 176, arm: 160, ankle: 22, hipW: 18, shW: 38, hand: 56, shoe: 96,
      body: { hip: 34, waist: 32, chest: 34, sh: 36 },
      legW: { thigh: 28, knee: 20, calf: 22, ankle: 15 }, armW: { up: 22, el: 18, fo: 19, wr: 15 },
      skin: '#f7a77e', face: { nose: 'button', ear: 0, brow: 1, cheek: '#ff7f86' },
      hair: { type: 'bob', color: INK },
      hat: { type: 'bobble', color: PAL.violet, pom: '#ffffff' },
      top: { type: 'jumper', color: PAL.tomato, band: PAL.cream, ease: 30, low: -.46, long: .66 },
      bottom: { type: 'shorts', color: PAL.bottle, len: .36, w: 40 },
      shoes: { type: 'welly', color: PAL.sun, h: .44, sole: INK },
      acc: {},
      over: { stand: { root: [0, -.97], lean: 5, ptilt: 5, tilt: -6, head: { tilt: 8 }, lB: { f: [-.16, 0], a: -6 }, lF: { f: [.14, -.06], a: 40, b: 1 }, aB: { h: [-.12, .86], s: 'relax', b: -1, r: 0 }, aF: { h: [.30, .06], s: 'relax', b: -1, r: 0, k: [.26, .52] } } }
    },
    // Bo, the teen cousin: tall and sleepy, tracksuit with side stripes, socks and slides.
    bo: {
      id: 'bo', name: 'Bo', role: 'the teen cousin', seed: 37, expr: 'sleepy',
      head: 56, neck: 36, neckW: 20, torso: 196, leg: 376, arm: 304, ankle: 24, hipW: 22, shW: 42, hand: 68, shoe: 104,
      body: { hip: 40, waist: 36, chest: 40, sh: 42 },
      legW: { thigh: 40, knee: 26, calf: 28, ankle: 16 }, armW: { up: 25, el: 20, fo: 21, wr: 16 },
      skin: '#f1c7a3', face: { nose: 'long', ear: 1, brow: 0, eyeY: -.42 },
      hair: { type: 'mop', color: INK },
      top: { type: 'track', color: PAL.sky, stripe: PAL.tomato, sleeve: 1, ease: 22 },
      bottom: { type: 'wide', color: PAL.sky, w: [66, 54, 48], crop: .9, gather: 1, stripe: PAL.tomato },
      socks: { color: '#ffffff', h: .24 },
      shoes: { type: 'slide', color: INK, sock: '#ffffff', stripe: '#ffffff' },
      acc: {},
      over: { stand: { turn: .3, root: [.06, -.95], lean: -8, arch: -.14, ptilt: -4, tilt: 6, shrug: .35, head: { tilt: 20, dx: .22, dy: .06 }, lB: { f: [-.14, 0], a: -4 }, lF: { f: [.18, 0], a: 6 }, aB: { h: [-.02, .62], s: 'pocket', b: -1, r: 0 }, aF: { h: [.06, .62], s: 'pocket', b: 1, r: 0 } } }
    },
    zuzu: {
      id: 'zuzu', name: 'Zuzu', role: 'the little one', seed: 53, expr: 'grin',
      head: 64, neck: 10, neckW: 22, torso: 112, leg: 178, arm: 168, ankle: 20, hipW: 18, shW: 36, hand: 58, shoe: 88,
      body: { hip: 32, waist: 30, chest: 32, sh: 34 },
      legW: { thigh: 30, knee: 21, calf: 24, ankle: 15 }, armW: { up: 22, el: 18, fo: 19, wr: 15 },
      skin: '#3e2116', face: { nose: 'button', ear: 1, brow: 1 },
      hair: { type: 'puffs', color: INK },
      top: { type: 'hoodie', color: PAL.olive, low: -0.62, ease: 44 },
      bottom: { type: 'bare' },
      socks: { color: PAL.tangerine, h: 0.24 },
      shoes: { type: 'trainer', color: '#ffffff', sole: '#ffffff', stripe: PAL.tomato, big: 1 },
      acc: {},
      over: { stand: { root: [0, -.96], lean: -9, ptilt: -8, tilt: 6, head: { tilt: -20 }, lB: { f: [-.30, 0], a: -6 }, lF: { f: [.30, 0], a: 10 }, aB: { h: [-.36, .66], s: 'open', b: -1, r: 30 }, aF: { h: [.12, .48], s: 'fist', b: 1, r: 30 } } }
    },
    biscuit: {
      id: 'biscuit', name: 'Biscuit', role: 'the dog', seed: 61, dog: true, expr: 'happy',
      body: 236, bodyH: 88, leg: 132, head: 76, snout: 54, paw: 30, legW: 24,
      color: PAL.tangerine, patch: '#ffffff', ear: INK, collar: PAL.violet, nose: INK
    }
  };
  const IDS = ['dex', 'rosa', 'mo', 'lena', 'pip', 'bo', 'zuzu', 'biscuit'];
  // round-1 ids, kept as aliases for this round only so older pages still draw
  const ALIASES = { dele: 'dex', femi: 'mo', mira: 'lena' };
  for (const a in ALIASES) CAST[a] = CAST[ALIASES[a]];

  // ------------------------------------------------------------------ palettes: 'bright' (default) | 'editorial'
  // The shared Round 3 map (bright -> editorial), plus this kit's own names. Any other colour maps through its
  // nearest family (same hue shift, saturation ratio and lightness squeeze). Ink stays; natural skin stays.
  const FAMILY = [
    ['#ffe27a', '#d8a84e'], ['#ffe47a', '#d8a84e'], ['#ff9ac3', '#d9957f'], ['#ff99c2', '#d9957f'],
    ['#9263d1', '#7b5e8c'], ['#9466cf', '#7b5e8c'], ['#f8862f', '#d9783f'], ['#ff7a36', '#d9783f'],
    ['#f8483a', '#c4553d'], ['#ee3f2c', '#c4553d'], ['#717f1c', '#8a8a45'], ['#9ea33b', '#8a8a45'],
    ['#14704a', '#23432f'], ['#22492f', '#23432f'], ['#7fd0ff', '#5f7fa0'], ['#6cc3f2', '#5f7fa0'],
    ['#fff1d6', '#f3e6c8'], ['#fff3c9', '#f3e6c8'], ['#ffffff', '#f6eedc'], ['#c6a2f5', '#9c8ab0'],
    ['#b08fea', '#9c8ab0'], ['#e6d6ff', '#dcd3e3'], ['#ffc9df', '#e8c2b4'], ['#ff7c62', '#d8775c'],
    ['#ffb48a', '#e2a47f'], ['#9fe3c8', '#a9c9b5']];
  const hex6 = c => { c = String(c).trim().toLowerCase(); if (/^#[0-9a-f]{3}$/.test(c)) c = '#' + c[1] + c[1] + c[2] + c[2] + c[3] + c[3]; return /^#[0-9a-f]{6}$/.test(c) ? c : null; };
  function toHSL(c) {
    const n = parseInt(c.slice(1), 16), r = (n >> 16 & 255) / 255, g = (n >> 8 & 255) / 255, b = (n & 255) / 255;
    const mx = Math.max(r, g, b), mn = Math.min(r, g, b), l = (mx + mn) / 2, d = mx - mn;
    let h = 0, s = 0;
    if (d) { s = d / (1 - Math.abs(2 * l - 1)); h = mx === r ? ((g - b) / d) % 6 : mx === g ? (b - r) / d + 2 : (r - g) / d + 4; h = (h * 60 + 360) % 360; }
    return [h, s, l];
  }
  function fromHSL(h, s, l) {
    h = ((h % 360) + 360) % 360; s = clamp(s, 0, 1); l = clamp(l, 0, 1);
    const c = (1 - Math.abs(2 * l - 1)) * s, x = c * (1 - Math.abs((h / 60) % 2 - 1)), m = l - c / 2;
    const [r, g, b] = h < 60 ? [c, x, 0] : h < 120 ? [x, c, 0] : h < 180 ? [0, c, x] : h < 240 ? [0, x, c] : h < 300 ? [x, 0, c] : [c, 0, x];
    return '#' + [r, g, b].map(v => Math.round((v + m) * 255).toString(16).padStart(2, '0')).join('');
  }
  function editorialOf(c) {
    const k = hex6(c); if (!k) return c;
    const hit = FAMILY.find(f => f[0] === k); if (hit) return hit[1];
    const [h, s, l] = toHSL(k);
    if (s < .12) return l > .86 ? '#f6eedc' : k;                       // greys and ink stay, near-whites go warm
    let best = null, bd = 1e9;
    for (const f of FAMILY) {
      const [fh, fs, fl] = toHSL(f[0]); if (fs < .12) continue;
      const dh = Math.min(Math.abs(h - fh), 360 - Math.abs(h - fh)) / 180, d = dh * dh * 12 + (s - fs) * (s - fs) + (l - fl) * (l - fl);
      if (d < bd) { bd = d; best = f; }
    }
    const [bh, bs, bl] = toHSL(best[0]), [eh, es, el] = toHSL(best[1]);
    let dh = eh - bh; if (dh > 180) dh -= 360; if (dh < -180) dh += 360;
    const nl = l <= bl ? l * el / bl : 1 - (1 - l) * (1 - el) / (1 - bl);
    return fromHSL(h + dh, s * Math.min(.8, es / bs), nl);
  }
  const PAL_BRIGHT = Object.assign({}, PAL);
  const CAST_BRIGHT = JSON.parse(JSON.stringify(IDS.reduce((o, id) => (o[id] = CAST[id], o), {})));
  const STYLISED_SKIN = new Set(['#ff9cb6']);                         // Rosa's pink: goes dusty rose
  const LITERALS = ['#fff', '#ffffff', '#5b1020'];                     // colours written into the drawing code
  let PALETTE = 'bright', EDMAP = null;
  function buildMap() {
    const m = {}, add = c => { const k = hex6(c); if (k && k !== hex6(INK)) m[k] = editorialOf(k); };
    Object.values(PAL_BRIGHT).forEach(add); LITERALS.forEach(add);
    const walk = (v, key) => { if (typeof v === 'string') { if (key === 'skin' && !STYLISED_SKIN.has(hex6(v))) return; add(v); } else if (v && typeof v === 'object') for (const k in v) walk(v[k], k); };
    walk(CAST_BRIGHT); return m;
  }
  // map a colour for the current palette (drawing code and literals pass through here; unknown colours unchanged)
  function pc(c) {
    if (!EDMAP || typeof c !== 'string') return c;
    const k = hex6(c); if (k) return EDMAP[k] || c;
    const m = /^rgba\(\s*255\s*,\s*255\s*,\s*255\s*,\s*([\d.]+)\s*\)$/.exec(c);
    return m ? `rgba(246,238,220,${m[1]})` : c;
  }
  function setPalette(name) {
    const ed = name === 'editorial';
    EDMAP = ed ? (buildMap()) : null; PALETTE = ed ? 'editorial' : 'bright';
    for (const k in PAL_BRIGHT) PAL[k] = ed && k !== 'ink' ? editorialOf(PAL_BRIGHT[k]) : PAL_BRIGHT[k];
    // rebuild every outfit, accessory and print from the bright originals
    const walk = (src, dst, key) => {
      for (const k in src) {
        const v = src[k];
        if (v && typeof v === 'object') { if (!dst[k] || typeof dst[k] !== 'object') dst[k] = Array.isArray(v) ? [] : {}; walk(v, dst[k], k); }
        else if (typeof v === 'string' && hex6(v)) dst[k] = !ed || (k === 'skin' && !STYLISED_SKIN.has(hex6(v))) ? v : EDMAP[hex6(v)] || v;
        else dst[k] = v;
      }
    };
    for (const id of IDS) walk(CAST_BRIGHT[id], CAST[id]);
    return PALETTE;
  }

  // ------------------------------------------------------------------ poses
  // Units: root & feet in leg lengths (y up is negative, 0 = ankle at its standing height);
  // hands relative to the shoulder in arm lengths; angles in degrees.
  // leg: { f:[x,y], a: shoe angle (+ = toe down), b: knee side (+1 forward), r: joint roundness, k: knee override }
  // arm: { h:[x,y], s: hand shape, b: elbow side, r: hand rotation, z: 'front'|'back', k: elbow override }
  const lg = (x, y, a, b, x2) => Object.assign({ f: [x, y], a: a || 0, b: b == null ? 1 : b }, x2);
  const am = (x, y, s, b, r, z, x2) => Object.assign({ h: [x, y], s: s || 'relax', b: b == null ? -1 : b, r: r || 0, z: z || 'front' }, x2);
  function swap(p) {
    const q = Object.assign({}, p);
    q.lB = Object.assign({}, p.lF); q.lF = Object.assign({}, p.lB);
    q.aB = Object.assign({}, p.aF, { z: (p.aB || {}).z }); q.aF = Object.assign({}, p.aB, { z: (p.aF || {}).z });
    if (p.smear) q.smear = [].concat(p.smear).map(s => Object.assign({}, s, { limb: { aB: 'aF', aF: 'aB', lB: 'lF', lF: 'lB' }[s.limb] }));
    return q;
  }
  const X = (base, over) => merge(base, over);

  // stand: contrapposto, held, with a slow secondary wiggle
  const STAND = { turn: .15, root: [.02, -.955], lean: -3, ptilt: 7, tilt: -5, head: { tilt: -6 },
    lB: lg(-.30, 0, -4), lF: lg(.25, 0, 6), aB: am(-.14, .92, 'relax', -1, 6), aF: am(.13, .55, 'fist', 1, 30) };
  // walk: contact, down, passing, up (x2), profile-ish strut
  const WK = { turn: .8, lean: 5, aB: { z: 'front' }, aF: { z: 'back' } };
  const W0 = X(WK, { root: [0, -.935], ptilt: 5, head: { tilt: -3 }, lF: lg(.40, -.02, -20), lB: lg(-.38, -.04, 32), aB: am(.30, .80, 'relax', -1, -16, 'front'), aF: am(-.32, .82, 'relax', -1, 24, 'back') });
  const W1 = X(WK, { root: [0, -.885], ptilt: 2, head: { tilt: 2, dy: .03 }, lF: lg(.20, 0, 0), lB: lg(-.44, -.17, 58), aB: am(.24, .84, 'relax', -1, -10, 'front'), aF: am(-.26, .86, 'relax', -1, 18, 'back') });
  const W2 = X(WK, { root: [.01, -.96], ptilt: -2, head: { tilt: 0 }, lF: lg(0, 0, 0), lB: lg(.04, -.21, 14), aB: am(.02, .94, 'relax', -1, 0, 'front'), aF: am(-.02, .94, 'relax', -1, 0, 'back') });
  const W3 = X(WK, { root: [.02, -.99], ptilt: -4, head: { tilt: -4, dy: -.02 }, lF: lg(-.22, -.02, 20), lB: lg(.30, -.07, -10), aB: am(-.18, .90, 'relax', -1, 12, 'front'), aF: am(.16, .90, 'relax', -1, -8, 'back') });
  // run
  const RK = { turn: .9, lean: 15, expr: 'focus', aB: { z: 'front' }, aF: { z: 'back' } };
  const R0 = X(RK, { root: [.04, -.90], lF: lg(.36, -.03, -12), lB: lg(-.50, -.32, 64), aB: am(.30, .38, 'fist', -1, -30, 'front'), aF: am(-.38, .50, 'fist', -1, 0, 'back') });
  const R1 = X(RK, { root: [.02, -.82], lF: lg(.12, 0, 4), lB: lg(-.36, -.50, 90), aB: am(.18, .50, 'fist', -1, -20, 'front'), aF: am(-.24, .56, 'fist', -1, 0, 'back') });
  const R2 = X(RK, { root: [0, -.93], lF: lg(-.30, -.02, 38), lB: lg(.30, -.34, -6), aB: am(-.34, .52, 'fist', -1, 10, 'front'), aF: am(.30, .40, 'fist', -1, -30, 'back'),
    smear: [{ limb: 'aB', from: [.30, .38] }, { limb: 'lB', from: [-.36, -.50] }] });
  const R3 = X(RK, { root: [.04, -1.0], air: .07, lF: lg(-.56, -.18, 58), lB: lg(.40, -.12, -18), aB: am(-.38, .46, 'fist', -1, 10, 'front'), aF: am(.34, .38, 'fist', -1, -30, 'back') });
  // skate (board under the feet; on-board feet at y = -BOARD_H)
  const BH = -.105;
  const SK = { turn: .85, board: { x: .04 }, aB: { z: 'front' }, aF: { z: 'back' } };
  const SP0 = X(SK, { lean: 18, root: [.0, -.78], head: { tilt: -8 }, lF: lg(.24, BH, 0, 1), lB: lg(.10, 0, -4, 1), aB: am(-.28, .58, 'open', -1, 20, 'front'), aF: am(.42, .46, 'open', -1, -20, 'back'), expr: 'focus' });
  const SP1 = X(SK, { lean: 24, root: [-.02, -.70], head: { tilt: -14 }, lF: lg(.24, BH, 0, 1), lB: lg(-.30, 0, 26, 1), aB: am(.26, .48, 'open', -1, -10, 'front'), aF: am(-.40, .52, 'open', -1, 20, 'back'), expr: 'focus' });
  const SP2 = X(SK, { lean: 28, root: [-.03, -.72], head: { tilt: -18 }, lF: lg(.24, BH, 0, 1), lB: lg(-.66, -.07, 58, 1), aB: am(.46, .34, 'open', -1, -20, 'front'), aF: am(-.50, .38, 'open', -1, 30, 'back'),
    smear: [{ limb: 'lB', from: [-.30, 0] }], expr: 'grin' });
  const SP3 = X(SK, { lean: 32, root: [-.03, -.76], head: { tilt: -20 }, lF: lg(.24, BH, 0, 1), lB: lg(-.80, -.46, 78, 1), aB: am(.56, .22, 'open', -1, -30, 'front'), aF: am(-.58, .10, 'open', -1, 40, 'back'), expr: 'grin' });
  const SG0 = X(SK, { turn: .5, lean: 5, root: [.02, -.86], head: { tilt: -4 }, lF: lg(.30, BH, 0, 1), lB: lg(-.22, BH, 0, 1), aB: am(-.40, .62, 'relax', 1, 10, 'front'), aF: am(.40, .56, 'relax', -1, -10, 'back'), expr: 'cool' });
  const SG1 = X(SG0, { root: [.02, -.84], lean: 7, head: { tilt: -2, dy: .02 }, aB: am(-.44, .56, 'relax', 1, 14, 'front'), aF: am(.44, .50, 'relax', -1, -14, 'back') });
  // jump
  const J = {
    j0: { turn: .2, root: [0, -.95], lB: lg(-.2, 0), lF: lg(.2, 0), aB: am(-.1, .9), aF: am(.1, .9), expr: 'neutral' },
    j1: { turn: .25, root: [-.02, -.66], lean: 30, sq: [1.07, .93], lF: lg(.25, 0, 0), lB: lg(-.18, 0, 0), aB: am(-.60, .40, 'open', 1, 30), aF: am(-.48, .52, 'open', 1, 30), head: { tilt: 14 }, expr: 'focus', fr: 2 },
    j2: { turn: .2, root: [0, -1.04], air: .12, lean: 4, sq: [.92, 1.08], lF: lg(.08, .04, 52), lB: lg(-.06, .05, 58), aB: am(.42, -.78, 'open', 1, 0), aF: am(.56, -.66, 'open', 1, 0),
      head: { tilt: -14 }, expr: 'grin' },
    j3: { turn: .2, root: [0, -.92], air: .46, lean: 6, lF: lg(.30, -.40, -15, 1), lB: lg(-.12, -.30, 34, 1), aB: am(-.56, -.36, 'open', 1, 10), aF: am(.62, -.40, 'open', -1, -10), expr: 'grin' },
    j4: { turn: .2, root: [0, -.95], air: .62, lean: 2, lF: lg(.54, -.24, -22, 1), lB: lg(-.52, -.40, 46, 1), aB: am(-.64, -.50, 'open', 1, 10), aF: am(.64, -.56, 'open', -1, -10), head: { tilt: -14 }, expr: 'grin', fr: 2 },
    j5: { turn: .2, root: [0, -.95], air: .64, lean: 0, lF: lg(.56, -.20, -26, 1), lB: lg(-.54, -.36, 50, 1), aB: am(-.66, -.44, 'open', 1, 20), aF: am(.66, -.50, 'open', -1, -20), head: { tilt: -16 }, expr: 'grin' },
    j6: { turn: .2, root: [0, -1.03], air: .32, sq: [.93, 1.09], lF: lg(.10, .05, 32), lB: lg(-.08, .04, 26), aB: am(-.36, -.82, 'open', 1, 0), aF: am(.38, -.86, 'open', -1, 0), head: { tilt: -4 }, expr: 'o' },
    j7: { turn: .2, root: [0, -.58], lean: 22, sq: [1.15, .85], lF: lg(.36, 0, 0), lB: lg(-.32, 0, 0), aB: am(-.22, .52, 'open', 1, 20), aF: am(.46, .42, 'open', -1, -20), head: { tilt: 16 }, expr: 'squint', fr: 2 },
    j8: { turn: .2, root: [0, -1.0], sq: [.95, 1.06], lean: -6, lF: lg(.26, 0), lB: lg(-.22, 0), aB: am(-.36, .48, 'open', 1, 20), aF: am(.36, .44, 'open', -1, -20), head: { tilt: -8 }, expr: 'grin' },
    j9: { turn: .2, root: [0, -.96], lean: -2, lF: lg(.24, 0), lB: lg(-.22, 0), aB: am(-.14, .88), aF: am(.16, .86), head: { tilt: -4 }, expr: 'grin', fr: 3 }
  };
  // dance A: point & pop; dance B: noodle shuffle
  const DA0 = { turn: .2, root: [.05, -.90], ptilt: 12, lean: -6, tilt: -10, lF: lg(.30, 0, -8, 1), lB: lg(-.24, 0, 4, 1), aF: am(.46, -.84, 'point', 1, 0), aB: am(.0, .52, 'fist', 1, 150), head: { tilt: -16 }, expr: 'grin' };
  const DA1 = X(DA0, { root: [.02, -.82], ptilt: 4, lean: 0, tilt: 0, head: { tilt: -4 }, aF: am(.36, .10, 'point', 1, 0), smear: [{ limb: 'aF', from: [.46, -.84] }], lF: lg(.28, 0, -4, 1), lB: lg(-.26, 0, 4, 1) });
  const DA2 = X(DA0, { root: [-.04, -.90], ptilt: -12, lean: 7, tilt: 12, head: { tilt: 14 }, aF: am(-.30, .86, 'point', 1, 0), lF: lg(.22, 0, 6, 1), lB: lg(-.32, 0, -6, 1) });
  const DA3 = X(DA0, { root: [0, -.82], ptilt: -4, lean: 0, tilt: 0, head: { tilt: 0 }, aF: am(.30, .0, 'point', 1, 0), smear: [{ limb: 'aF', from: [-.30, .86] }], lF: lg(.26, 0, 0, 1), lB: lg(-.28, 0, 0, 1) });
  const DB0 = { turn: .1, root: [-.03, -.86], lean: -9, ptilt: -8, tilt: 8, lF: lg(.28, 0, -14, -1, { r: .9 }), lB: lg(-.24, 0, 14, 1, { r: .9 }), aB: am(-.62, .30, 'open', 1, 20), aF: am(-.18, .56, 'open', 1, 30), head: { tilt: 10 }, expr: 'grin' };
  const DB1 = { turn: .1, root: [0, -.80], lean: 0, lF: lg(.30, 0, 10, 1, { r: .9 }), lB: lg(-.30, 0, -10, -1, { r: .9 }), aB: am(-.06, .70, 'open', -1, 0), aF: am(.34, .62, 'open', -1, -10), head: { tilt: 0 }, expr: 'happy',
    smear: [{ limb: 'aB', from: [-.62, .30] }, { limb: 'aF', from: [-.18, .56] }] };
  const DB2 = { turn: .1, root: [.03, -.86], lean: 9, ptilt: 8, tilt: -8, lF: lg(.24, 0, 14, -1, { r: .9 }), lB: lg(-.28, 0, -14, 1, { r: .9 }), aB: am(.24, .56, 'open', -1, -30), aF: am(.64, .28, 'open', -1, -20), head: { tilt: -10 }, expr: 'grin' };
  const DB3 = { turn: .1, root: [0, -.80], lean: 0, lF: lg(.30, 0, -10, 1, { r: .9 }), lB: lg(-.30, 0, 10, -1, { r: .9 }), aB: am(-.10, .70, 'open', 1, 0), aF: am(.20, .66, 'open', 1, 0), head: { tilt: 2 }, expr: 'happy',
    smear: [{ limb: 'aF', from: [.64, .28] }, { limb: 'aB', from: [.24, .56] }] };
  // phone (scrolling)
  const PH = { turn: .22, root: [.02, -.955], lean: 4, ptilt: 6, tilt: 3, head: { tilt: 26, dx: .05 }, expr: 'blank',
    lB: lg(-.20, 0, 0), lF: lg(.22, -.01, 5), aF: am(.14, .36, 'phone', -1, -40, 'front', { tt: 0 }), aB: am(-.05, .58, 'pocket', 1) };
  // shrug
  const SH = { turn: .1, root: [0, -.95], shrug: 1, lean: -2, ptilt: -7, tilt: 4, head: { tilt: 12, nl: .25 }, expr: 'meh',
    lF: lg(.22, 0, 4), lB: lg(-.25, 0, -4), aF: am(.52, .40, 'palm', -1, -40), aB: am(-.52, .42, 'palm', 1, 40) };
  // point (one-shot: wind-up, smear, overshoot, settle, held)
  const PT = { turn: .3, root: [.02, -.93], lean: 8, lF: lg(.32, 0, -4), lB: lg(-.26, 0, 4), aB: am(-.10, .54, 'fist', -1, -20), head: { tilt: -4 }, expr: 'shout' };
  // hug (arms around someone standing ~0.5 leg-lengths ahead)
  const HG = { turn: .55, root: [.06, -.94], lean: 10, lF: lg(.16, 0, 0), lB: lg(-.34, -.34, 64, 1), aF: am(.50, .12, 'relax', -1, 60, 'back'), aB: am(.56, .16, 'relax', 1, -50, 'front'), head: { tilt: -6, dx: .05 }, expr: 'happy' };
  // wave
  const WV = { turn: .1, root: [.02, -.95], ptilt: 8, lean: -4, tilt: -6, lB: lg(-.26, 0, -4), lF: lg(.22, 0, 4), aB: am(-.12, .92, 'relax', -1, 6), head: { tilt: -6 }, expr: 'smile' };
  // (wave keys keep the hand at about head height so it reads in a crowd)

  const POSES = {
    stand: { loop: true, hold: 8, keys: [STAND, X(STAND, { head: { tilt: -4 }, aB: { h: [-.13, .93], r: 2 } }), X(STAND, { tilt: -6, head: { tilt: -8, dy: -.02 }, aF: { r: 36 } })] },
    lean: { loop: true, hold: 10, keys: [
      { turn: .3, root: [.04, -.93], lean: -13, arch: .04, tilt: 5, ptilt: -6, head: { tilt: 10, dx: -.05 }, expr: 'bored', legs: 'BF',
        lB: lg(.30, 0, 0, 1), lF: lg(.10, -.03, 28, 1, { r: .8 }), aB: am(-.02, .62, 'pocket', -1), aF: am(.10, .60, 'pocket', 1) },
      { turn: .3, root: [.04, -.93], lean: -13, arch: .04, tilt: 5, ptilt: -6, head: { tilt: 13, dx: -.05 }, expr: 'bored', legs: 'BF',
        lB: lg(.30, 0, 0, 1), lF: lg(.10, -.05, 36, 1, { r: .8 }), aB: am(-.02, .62, 'pocket', -1), aF: am(.10, .60, 'pocket', 1) }] },
    walk: { loop: true, hold: 1, stride: .2, keys: [W0, W1, W2, W3, swap(W0), swap(W1), swap(W2), swap(W3)] },
    run: { loop: true, hold: 1, stride: .3, keys: [R0, R1, R2, R3, swap(R0), swap(R1), swap(R2), swap(R3)] },
    jump: { loop: true, hold: 1, hero: 4, keys: [J.j0, J.j1, J.j2, J.j3, J.j4, J.j5, J.j6, J.j7, J.j8, J.j9] },
    skate: { loop: true, hold: 1, stride: .16, keys: [SP0, SP1, SP2, SP3, SG0, SG0, SG1, SG1] },
    skate_push: { loop: true, hold: 1, hero: 2, stride: .16, keys: [SP0, SP1, SP2, SP3] },
    skate_glide: { loop: true, hold: 3, stride: .16, keys: [SG0, SG1] },
    sit: { loop: true, hold: 9, keys: [
      { seat: 1, turn: .3, root: [-.06, 0], lean: -9, tilt: 4, legs: 'FB', lF: lg(.44, 0, -10, 1), lB: lg(.52, -.16, 18, 1, { r: .7 }), aB: am(-.36, .66, 'open', 1, 70), aF: am(.40, .42, 'relax', -1, 10), head: { tilt: -6 }, expr: 'smile' },
      { seat: 1, turn: .3, root: [-.06, 0], lean: -9, tilt: 4, legs: 'FB', lF: lg(.44, 0, -10, 1), lB: lg(.54, -.20, 26, 1, { r: .7 }), aB: am(-.36, .66, 'open', 1, 70), aF: am(.40, .42, 'relax', -1, 10), head: { tilt: -9 }, expr: 'smile' }] },
    slouch: { loop: true, hold: 10, keys: [
      { turn: .25, root: [.09, -.92], lean: -9, arch: -.16, head: { tilt: 20, dx: .30, dy: .12 }, shrug: -.2, expr: 'bored', lB: lg(-.16, 0, 0, 1), lF: lg(.26, -.02, 10, 1), aB: am(.04, 1.04, 'relax', 1, 0), aF: am(.06, .62, 'pocket', 1) },
      { turn: .25, root: [.09, -.92], lean: -9, arch: -.16, head: { tilt: 22, dx: .30, dy: .14 }, shrug: -.25, expr: 'bored', lB: lg(-.16, 0, 0, 1), lF: lg(.26, -.02, 10, 1), aB: am(.06, 1.05, 'relax', 1, 6), aF: am(.06, .62, 'pocket', 1) }] },
    dance_a: { loop: true, hold: 2, keys: [DA0, DA1, DA2, DA3] },
    dance_b: { loop: true, hold: 2, keys: [DB0, DB1, DB2, DB3] },
    phone: { loop: true, hold: 3, keys: [PH, X(PH, { aF: { tt: .5 } }), X(PH, { aF: { tt: 1 }, lF: { f: [.22, -.03], a: 14 } }), X(PH, { aF: { tt: .5 }, head: { tilt: 28 } })] },
    shrug: { loop: true, hold: 4, keys: [X(SH, { shrug: .2, head: { tilt: 0, nl: .9 }, aF: { h: [.30, .62] }, aB: { h: [-.30, .64] }, expr: 'neutral' }), X(SH, { shrug: 1.15, aF: { h: [.56, .36] }, aB: { h: [-.56, .38] } }), SH, SH, X(SH, { head: { tilt: 14 } })], hero: 2 },
    point: { loop: false, hold: 1, hero: 3, keys: [
      X(PT, { lean: -10, root: [-.03, -.92], aF: am(-.12, .38, 'fist', -1, 0), head: { tilt: 4 }, expr: 'o' }),
      X(PT, { lean: 12, aF: am(1.16, -.04, 'point', 1, 0), smear: [{ limb: 'aF', from: [-.12, .38] }], expr: 'shout' }),
      X(PT, { lean: 15, root: [.06, -.92], lF: lg(.38, 0, -6), aF: am(1.04, -.22, 'point', 1, -8) }),
      X(PT, { aF: am(.98, -.10, 'point', 1, 0) }),
      X(PT, { aF: am(.98, -.08, 'point', 1, 4), head: { tilt: -6 } })] },
    hug: { loop: true, hold: 6, keys: [HG, X(HG, { lean: 12, lB: { f: [-.38, -.40], a: 70 }, head: { tilt: -9 } })] },
    wave: { loop: true, hold: 2, keys: [
      X(WV, { aF: am(.30, -.78, 'wave', -1, -20) }),
      X(WV, { aF: am(.50, -.66, 'wave', -1, 22), smear: [{ limb: 'aF', from: [.30, -.78] }] }),
      X(WV, { aF: am(.54, -.62, 'wave', -1, 34) }),
      X(WV, { aF: am(.34, -.76, 'wave', -1, -14), smear: [{ limb: 'aF', from: [.54, -.62] }] })], hero: 0 }
  };
  POSES.dance = { loop: true, hold: 2, keys: POSES.dance_a.keys.concat(POSES.dance_a.keys, POSES.dance_b.keys, POSES.dance_b.keys) };

  // ---- at the table. opts.seat = seat height in px above y (the floor); opts.table = { y: table-top height
  //      in px above y, x: px from the seat point (opts.x) to the table's near edge }. Hands given as tb: [x, y]
  //      sit in table space (arm lengths from the near edge, y negative = above the top); fl: 1 lays the forearm
  //      flat on the top; at: 'chin' | 'mouth' puts the hand there; fa = fork angle (deg, 0 = forward, 90 = down).
  const SB = { seat: 1, turn: .35, root: [-.06, 0], legs: 'FB', lF: lg(.40, 0, -6, 1), lB: lg(.47, 0, 4, 1, { r: .7 }), head: { tilt: 4 } };
  const ON = (x, y, s, r, z, x2) => am(0, 0, s || 'relax', 1, r == null ? -6 : r, z || 'front', Object.assign({ tb: [x, y] }, x2));
  const ST = X(SB, { lean: 6, tilt: 2, expr: 'neutral', aB: ON(.30, -.03, 'relax', -6, 'back', { fl: 1 }), aF: ON(.44, -.03, 'relax', -6, 'front', { fl: 1 }) });
  const SE = X(ST, { lean: 9, head: { tilt: 12 }, aF: { fl: 0, s: 'fork', b: -1, r: 0 } });
  const SPH = X(SB, { lean: 12, arch: -.12, tilt: 6, head: { tilt: 34, dx: .06 }, expr: 'blank',
    aF: ON(-.04, .30, 'phone', -60, 'front', { tt: 0 }), aB: ON(-.12, .36, 'relax', 20, 'back') });
  const SA = X(SB, { lean: 20, tilt: 4, head: { tilt: -12, dx: .1 }, expr: 'ask',
    aF: am(.56, -.14, 'palm', -1, -70), aB: ON(.30, -.03, 'relax', -6, 'back', { fl: 1 }) });
  const SCH = X(SB, { lean: 20, tilt: 4, arch: -.04, head: { tilt: 12, dx: .04 }, expr: 'bored',
    aF: am(0, 0, 'fist', 1, 0, 'front', { at: 'chin', tk: [.12, -.02] }), aB: ON(.30, -.03, 'relax', -6, 'back', { fl: 1 }) });
  // standing: lean in and ask; pop; turn to camera
  const AK = X(STAND, { lean: 14, ptilt: 2, tilt: 6, head: { tilt: -10, dx: .12 }, expr: 'ask', aF: am(.44, -.20, 'palm', -1, -70), aB: am(-.10, .56, 'fist', 1, 150) });
  Object.assign(POSES, {
    sit_table: { loop: true, hold: 8, keys: [ST, X(ST, { head: { tilt: 6 }, aF: { r: -2 } })] },
    sit_eat: { loop: true, hold: 2, keys: [
      X(SE, { aF: { tb: [.36, -.01], fa: 80 }, fr: 3 }),
      X(SE, { lean: 6, head: { tilt: 2 }, aF: { tb: null, h: [.42, -.10], fa: -30 }, expr: 'o', smear: [{ limb: 'aF', from: [.46, .34] }], fr: 1 }),
      X(SE, { lean: 4, head: { tilt: -4 }, aF: { tb: null, at: 'mouth', fa: -160 }, expr: 'o', fr: 2 }),
      X(SE, { lean: 4, head: { tilt: -6 }, aF: { tb: null, h: [.30, .12], fa: -50 }, expr: 'chew', fr: 3 }),
      X(SE, { lean: 5, head: { tilt: -2, dy: .02 }, aF: { tb: null, h: [.32, .15], fa: -44 }, expr: 'chew2', fr: 3 })] },
    sit_reach: { loop: false, hold: 2, hero: 1, keys: [
      X(ST, { lean: 12, head: { tilt: 8, dx: .05 }, expr: 'smug', aF: { tb: [.90, -.10], fl: 0, s: 'fork', fa: 70, b: -1, r: 0 }, fr: 3 }),
      X(ST, { lean: 15, head: { tilt: 10, dx: .05 }, expr: 'smug', aF: { tb: [.92, 0], fl: 0, s: 'fork', fa: 86, b: -1, r: 0 }, fr: 2 }),
      X(ST, { lean: 11, head: { tilt: 4 }, expr: 'smile', aF: { tb: [.80, -.24], fl: 0, s: 'forkP', fa: 70, b: -1, r: 0 }, fr: 2 }),
      X(ST, { lean: 6, head: { tilt: -2 }, expr: 'smug', aF: { tb: [.48, -.40], fl: 0, s: 'forkP', fa: 60, b: -1, r: 0 }, fr: 6 })] },
    sit_chin: { loop: true, hold: 10, keys: [SCH, X(SCH, { head: { tilt: 14 }, expr: 'meh' })] },
    sit_phone: { loop: true, hold: 3, keys: [SPH, X(SPH, { aF: { tt: .5 } }), X(SPH, { aF: { tt: 1 } }), X(SPH, { aF: { tt: .5 }, head: { tilt: 36 } })] },
    sit_ask: { loop: true, hold: 3, hero: 1, keys: [X(SA, { lean: 14, aF: { h: [.44, -.04] } }), SA, X(SA, { aF: { h: [.58, -.26] }, head: { tilt: -15 } })] },
    sit_offer: { loop: false, hold: 2, hero: 1, keys: [
      X(ST, { lean: 14, expr: 'smile', aF: ON(.62, -.03, 'palm', 6, 'front', { fl: 1 }) }),
      X(ST, { lean: 22, expr: 'smile', head: { tilt: -4 }, aF: ON(.94, -.03, 'palm', 6, 'front', { fl: 1 }) })] },
    sit_pop: { loop: false, hold: 1, hero: 1, keys: [
      X(ST, { sq: [1.16, .86], lean: 2, head: { tilt: 10 }, expr: 'squint', fr: 1 }),
      X(SB, { sq: [.86, 1.18], lean: -6, tilt: -4, head: { tilt: -16 }, expr: 'o', burst: 1, aF: am(.40, -.74, 'open', -1, -10), aB: am(-.30, -.70, 'open', 1, 10, 'back'), fr: 1 }),
      X(ST, { sq: [1.05, .96], lean: 2, head: { tilt: -6 }, expr: 'grin', fr: 2 }),
      X(ST, { expr: 'grin', fr: 6 })] },
    ask: { loop: true, hold: 3, hero: 1, keys: [X(AK, { lean: 10, aF: { h: [.36, -.08] } }), AK, X(AK, { aF: { h: [.46, -.30] }, head: { tilt: -13 } })] },
    pop: { loop: false, hold: 1, hero: 1, keys: [
      X(STAND, { sq: [1.2, .82], root: [0, -.84], lean: 0, ptilt: 0, tilt: 0, lB: lg(-.24, 0), lF: lg(.24, 0), aB: am(-.18, .56, 'fist', 1, 0), aF: am(.18, .56, 'fist', -1, 0), head: { tilt: 10 }, expr: 'squint', fr: 1 }),
      X(STAND, { sq: [.84, 1.2], root: [0, -1.0], air: .05, lean: -4, ptilt: 4, tilt: 7, lB: lg(-.12, -.07, 34), lF: lg(.08, 0, -18), aB: am(-.30, -.80, 'open', 1, 20), aF: am(.58, -.46, 'open', -1, -34), head: { tilt: -22 }, expr: 'o', burst: 1, fr: 1 }),
      X(STAND, { sq: [1.06, .95], root: [0, -.94], lean: 8, ptilt: -4, tilt: 4, lB: lg(-.26, 0, -6), lF: lg(.20, -.03, 20), aB: am(-.18, .66, 'relax', 1, 0), aF: am(.50, -.08, 'open', -1, -40), head: { tilt: 6 }, expr: 'smug', fr: 2 }),
      X(STAND, { lean: 2, head: { tilt: 2 }, aF: am(.30, .40, 'relax', 1, 0), expr: 'blank', fr: 6 })] },
    // head turn to camera: profile, ONE smear drawing, front with overshoot, settle (opts.look does it on any pose)
    look: { loop: false, hold: 1, hero: 2, keys: [X(STAND, { fr: 3 }), X(STAND, { head: { front: .5 }, fr: 1 }), X(STAND, { head: { front: 1, tilt: -10 }, expr: 'o', fr: 1 }), X(STAND, { head: { front: 1, tilt: -3 }, fr: 6 })] }
  });

  // ------------------------------------------------------------------ Brain Dose Episode 01 cast
  // Drawn in the episode's editorial colours in either palette (setPalette leaves them alone). Shoe yellow is
  // read at draw time (POPW.C.shoe, else #F8CC00). Lavender is Future Sam's alone.
  // Look's final Ep01 values (team notes, 2026-12-06): shoe yellow and its shade; the lavender family is Future Sam's only
  const EP01 = { shoe: '#F8CC00', shoeShade: '#E0B000', lavender: '#B7A6E3', lavenderPale: '#E4DCF6', lavenderDeep: '#8F7CC2' };
  const SAM_SHOES = {
    battered: { type: 'lace', color: '#7d6b5d', sole: '#4f443c', shade: '#5c4e44', lace: '#3a302a', worn: 1, scuffCol: '#a08f80' },
    yellow: { type: 'lace', color: 'shoe', shade: 'shoeShade', sole: 'shoeShade', lace: INK },
    scuffed: { type: 'lace', color: 'shoe', shade: 'shoeShade', sole: 'shoeShade', lace: INK, scuff: 2 },
    // pilot revision 2: he starts in his oatmeal socks; the battered pair waits under the bench (opts.pair)
    socks: { type: 'sock', color: '#cfc8bc', shade: '#b4ac9f' }
  };
  // where the waiting pair rests (opts.pair), in Sam's leg lengths from opts.x / opts.y (x forward, y down): the
  // ground under each ankle, behind him by the bench end. shoe_on_v3 backs him into it and ends with his root at
  // SAM_PAIR_AFTER (info.pairMarks / info.afterShoes give both in page px).
  // At Sam's wardrobe mark (1520, 930), facing -1, scale EP01.SAM_SCALE these land on World's L.rest pair (POPW
  // wardrobe battered: 'resting', anchors.batteredRest): B = the far shoe, F = the near one, heel and toe within 3 px.
  const SAM_PAIR = { B: [-.763, -.03], F: [-.816, 0] }, SAM_PAIR_AFTER = [-.65, 0];
  const EPCAST = {
    // Sam: an ordinary man. Side-parted hair with a cowlick, a short beard, navy V-neck vest over a cream shirt with
    // rolled sleeves, straight charcoal trousers, oatmeal socks, big hands and feet. Three shoe states (opts.shoes).
    // His clothes stay clear of yellow, ochre, lavender and salmon (Look), and dark below the knee so the shoes read.
    sam: {
      id: 'sam', name: 'Sam', role: 'Brain Dose Ep01', ep: 1, seed: 89, expr: 'neutral',
      head: 66, neck: 20, neckW: 28, torso: 188, leg: 318, arm: 288, ankle: 24, hipW: 25, shW: 54, hand: 72, shoe: 122,
      body: { hip: 48, waist: 47, chest: 50, sh: 52, belly: 14 },
      legW: { thigh: 46, knee: 31, calf: 34, ankle: 21 }, armW: { up: 29, el: 25, fo: 29, wr: 22 },
      skin: '#c98b62', headK: [1.02, 1.0, 1.04], face: { nose: 'sam', ear: 1, brow: 1, beard: '#5a4032', eyeY: -.55 },
      hair: { type: 'side', color: '#3b2a22' },
      top: { type: 'vest', color: '#2f4160', shirt: '#f3e6c8', sleeve: .6, roll: 1, ease: 18, sleeveEase: 3 },
      bottom: { type: 'wide', color: '#3d3f45', w: [62, 54, 50], cuff: 0, lines: '#25272b', spotless: 1 },
      socks: { color: '#cfc8bc', h: .16 },   // oatmeal: reads on the slate wardrobe and the forest museum
      shoes: SAM_SHOES.battered, shoeStates: SAM_SHOES,
      cloth: { hem: 1, sleeve: 1, flap: 1 },   // v2 follow-through gains: vest hem + shirt tails, rolled sleeves, trouser flaps
      acc: {},
      over: { stand: { turn: .25, root: [.03, -.955], lean: 2, arch: -.06, ptilt: 5, tilt: -3, shrug: .15, head: { tilt: 5, dx: .04 },
        lB: { f: [-.22, 0], a: -4 }, lF: { f: [.18, 0], a: 8 }, aF: { h: [.06, .62], s: 'pocket', b: 1, r: 0 }, aB: { h: [-.10, .93], s: 'relax', b: -1, r: 4 } } }
    },
    // the museum guard: tiny (half Sam's height at the same scale), big head, pigeon chest, chin up, deadpan. Tall kepi
    // (hatTilt), terracotta blazer and kepi (velvet red: it reads on the forest museum field, where forest would vanish) with
    // ochre buttons and cuff braid, bow tie, white gloves, ink-navy trousers with an ochre stripe, polished shoes.
    guard: {
      id: 'guard', name: 'The guard', role: 'Brain Dose Ep01', ep: 1, seed: 97, expr: 'deadpan',
      head: 70, neck: 5, neckW: 26, torso: 92, leg: 92, arm: 100, ankle: 12, hipW: 16, shW: 32, hand: 42, shoe: 52,
      body: { hip: 40, waist: 40, chest: 44, sh: 36, bust: 16, belly: 6 },
      legW: { thigh: 24, knee: 18, calf: 19, ankle: 12 }, armW: { up: 19, el: 15, fo: 16, wr: 13 },
      skin: '#e3a882', headK: [1.06, .98], face: { nose: 'beak', ear: 1, brow: 2, tache: 'pencil' },
      hair: { type: 'trim', color: '#cfc6b6' },
      hat: { type: 'kepi', color: '#c4553d', band: INK, braid: '#d8a84e', tilt: 0 },
      // badge + radio: the two "security, not doorman" cues (a brass shield on his left breast, a black two-way radio
      // clipped at the belt on his right hip, short antenna up), drawn in every view; the badge hides in the back view
      top: { type: 'blazer', color: '#c4553d', shirt: '#f6eedc', buttons: '#d8a84e', cuff: '#d8a84e', sleeve: 1, ease: 10, sleeveEase: 6,
        badge: '#d8a84e', radio: '#1e1c24' },
      bottom: { type: 'wide', color: '#2a2f3a', w: [38, 32, 30], cuff: 0, stripe: '#d8a84e', lines: '#15181f' },
      gloves: '#f6eedc',
      shoes: { type: 'lace', color: INK, sole: INK, shade: '#3a3440', lace: '#4a4450', polish: 1 },
      cloth: { hem: 1, tails: 1.6, sleeve: .6, flap: .8, hat: 1 },   // v2: coat tails and the kepi lag a drawing behind
      acc: {},
      over: { stand: { turn: .7, root: [0, -.96], lean: -9, arch: .06, ptilt: -4, tilt: -6, head: { tilt: -16, dx: -.02 }, expr: 'deadpan',
        lB: { f: [-.06, 0], a: -10 }, lF: { f: [.08, 0], a: 10 }, aB: { h: [-.24, .70], s: 'fist', b: 1, r: 0, z: 'back' }, aF: { h: [-.18, .72], s: 'fist', b: 1, r: 0, z: 'back' } } }
    }
  };
  // Future Sam: the SAME model as Sam (face, hair, proportions), next month's version, not older. Told apart only
  // by treatment: the lavender family, a spotless outfit (no folds, no wear), a serene posture, nothing to carry.
  EPCAST.futuresam = merge(EPCAST.sam, {
    id: 'futuresam', name: 'Future Sam', expr: 'serene', seed: 90,
    top: { color: EP01.lavender, shirt: EP01.lavenderPale, spotless: 1 },
    bottom: { color: EP01.lavenderDeep, lines: '#6f5ea6', spotless: 1 },
    socks: { color: EP01.lavenderPale },
    shoes: { type: 'lace', color: EP01.lavenderPale, sole: EP01.lavender, shade: EP01.lavender, lace: EP01.lavenderDeep, worn: 0 },
    tint: { fill: EP01.lavender, k: .2, line: '#5e4f8f', face: '#3f3460' },
    over: { stand: { turn: .2, root: [0, -.965], lean: -3, arch: .02, ptilt: 3, tilt: -2, shrug: -.1, head: { tilt: -7 }, expr: 'serene',
      lB: { f: [-.20, 0], a: -4 }, lF: { f: [.16, 0], a: 8 }, aF: { h: [.12, .90], s: 'open', b: 1, r: -14 }, aB: { h: [-.16, .89], s: 'open', b: -1, r: 14 } } }
  });
  EPCAST.futuresam.shoeStates = null;
  EPCAST.futuresam.propCol = EP01.lavenderPale;
  const EP_IDS = ['sam', 'guard', 'futuresam'];
  for (const id of EP_IDS) CAST[id] = EPCAST[id];
  // Ep01 full production, §3-4: the friend at the overhead dinner (POPP.topdown; the side rig draws her face for
  // td_look_up). An ordinary adult, not Sam's model: deep-brown skin, near-black hair in a low bun (darker than the top,
  // so the head reads from above), a green-grey jumper. Editorial family; clear of salmon, lavender, shoe yellow,
  // the guard's terracotta, Sam's navy and the forest runner. Not in POPP.ep01 (the pilot's cast list).
  CAST.friend = merge(EPCAST.sam, {
    id: 'friend', name: 'The friend', seed: 101, expr: 'neutral', headK: [1.0, 1.0, 1.0],
    skin: '#8a573a', face: { nose: 'button', ear: 1, brow: 1, lash: 1, beard: null, eyeY: -.5 },
    hair: { type: 'bun', color: '#231a17' },
    top: { type: 'jumper', color: '#8c9e92', sleeve: 1, ease: 16, long: .2 }, cloth: null, over: {}, shoeStates: null,
    shoes: { type: 'lace', color: '#4a3f3a', sole: '#2e2724', shade: '#3a312d', lace: INK },
    td: { top: '#8c9e92', topShade: '#78897e', collar: '#e9dfca', hairHi: '#3a2c26', sleeve: .55 }
  });
  // Ep01 full production, §7: the two workers who build the wing round the shoes. Big beside the guard; overalls (the
  // boiler suit, no pocket pen, no logos) and plain caps; editorial colours that keep off terracotta, ochre, salmon,
  // lavender, shoe yellow and Sam's navy. Not in POPP.ids / POPP.ep01. worker_a: broad, a moustache, sky overalls, a
  // white cap; worker_b: lanky, a beard, mint overalls, a plum cap.
  const WORKER = { ep: 1, expr: 'neutral', cloth: { hem: .6, sleeve: .8, flap: 1 }, over: {}, socks: { color: '#3a3430', h: .12 } };
  CAST.worker_a = merge(WORKER, { id: 'worker_a', name: 'Worker A', role: 'Brain Dose Ep01 §7', seed: 103,
    head: 66, neck: 16, neckW: 34, torso: 206, leg: 318, arm: 298, ankle: 26, hipW: 30, shW: 64, hand: 80, shoe: 128,
    body: { hip: 60, waist: 62, chest: 64, sh: 62, belly: 30 },
    legW: { thigh: 54, knee: 38, calf: 40, ankle: 25 }, armW: { up: 36, el: 30, fo: 34, wr: 26 },
    skin: '#e2ad86', headK: [1.04, 1.0, 1.0], face: { nose: 'button', ear: 1, brow: 2, tache: 'walrus' },
    hair: { type: 'trim', color: '#4a3328' },
    top: { type: 'boiler', color: '#5f7fa0', armShade: '#55739a', sleeve: .52, roll: 1, ease: 22, pen: false },
    bottom: { type: 'wide', color: '#5f7fa0', w: [72, 64, 64], cuff: 1, lines: '#4a6787' },
    shoes: { type: 'lace', color: '#5a4436', sole: '#2e2724', shade: '#46352b', lace: '#2e2724' },
    acc: { cap: '#f6eedc' } });
  CAST.worker_b = merge(WORKER, { id: 'worker_b', name: 'Worker B', role: 'Brain Dose Ep01 §7', seed: 107,
    head: 62, neck: 24, neckW: 26, torso: 198, leg: 350, arm: 312, ankle: 22, hipW: 24, shW: 50, hand: 76, shoe: 120,
    body: { hip: 44, waist: 42, chest: 46, sh: 50, belly: 6 },
    legW: { thigh: 44, knee: 30, calf: 33, ankle: 20 }, armW: { up: 28, el: 23, fo: 27, wr: 21 },
    skin: '#7a4e36', headK: [.98, 1.04, 1.0], face: { nose: 'long', ear: 1, brow: 1, beard: '#2a1d17' },
    hair: { type: 'trim', color: '#1f1714' },
    top: { type: 'boiler', color: '#a9c9b5', armShade: '#9bbda8', sleeve: .5, roll: 1, ease: 18, pen: false },
    bottom: { type: 'wide', color: '#a9c9b5', w: [60, 52, 52], cuff: 1, lines: '#86a593' },
    shoes: { type: 'lace', color: '#4a3f3a', sole: '#2e2724', shade: '#3a312d', lace: '#2e2724' },
    acc: { cap: '#7b5e8c' } });

  // ---- Ep01 poses (any character can use them; written for Sam, the guard and Future Sam)
  const NEUT = { root: [0, -.97], lean: 0, ptilt: 0, tilt: 0, head: { tilt: 0 }, expr: 'neutral' };
  const GD = { turn: .7, root: [0, -.96], lean: -8, arch: .06, ptilt: -4, tilt: -6, head: { tilt: -14 }, expr: 'deadpan',
    lB: lg(-.06, 0, -10), lF: lg(.08, 0, 10), aB: am(-.24, .70, 'fist', 1, 0, 'back'), aF: am(-.18, .72, 'fist', 1, 0, 'back') };
  const HAT = (r, ao) => ({ at: 'hat', s: 'grip', b: 1, r: r || 0, z: 'front', ao: ao || [-1.65, .15] });   // fingers on the back of the band: the arm stays off the face
  const FS = X(SB, { seat: 1, turn: .4, lean: -5, tilt: -3, head: { tilt: -8 }, expr: 'serene',
    lF: { f: [.5, 0], a: -14, b: 1, sw: .07 }, lB: { f: [.5, 0], a: -8, b: 1, sw: -.02 },
    aF: am(.42, .62, 'relax', 1, 40), aB: am(-.34, .78, 'open', 1, 70, 'back') });
  const EP_POSES = {
    // the turnaround: front, three-quarter, profile, back (pick with drawing 0..3)
    turnaround: { loop: true, hold: 12, keys: [
      X(NEUT, { view: 'front', lB: lg(-.07, 0, 0, 1), lF: lg(.07, 0, 0, 1), aB: am(-.09, .94, 'relax', 1, -12), aF: am(.09, .94, 'relax', -1, 12) }),
      X(NEUT, { turn: .3, lB: lg(-.10, 0, 0), lF: lg(.10, 0, 0), aB: am(-.08, .94, 'relax', -1, 4), aF: am(.12, .93, 'relax', 1, -4) }),
      X(NEUT, { turn: 1, lB: lg(-.04, 0, 0), lF: lg(.04, 0, 0), aB: am(-.02, .96, 'relax', -1, 0), aF: am(.03, .96, 'relax', 1, 0) }),
      X(NEUT, { view: 'back', lB: lg(-.07, 0, 0, 1), lF: lg(.07, 0, 0, 1), aB: am(-.09, .94, 'relax', 1, -12), aF: am(.09, .94, 'relax', -1, 12) })] },
    // Sam reaches for the new shoes (longing), snaps back (guilty), settles; then the battered pair goes on
    reach_shoes: { loop: false, hold: 2, hero: 2, keys: [
      X(STAND, { turn: .45, lean: 6, head: { tilt: 14, dx: .05 }, expr: 'longing', lB: lg(-.24, 0, -2), lF: lg(.20, 0, 4), aF: am(.24, .52, 'relax', 1, 10), aB: am(-.06, .92, 'relax', -1, 4), fr: 6 }),
      X(STAND, { turn: .6, lean: 16, root: [.08, -.94], head: { tilt: 16, dx: .06 }, expr: 'longing', lB: lg(-.34, 0, 18), lF: lg(.32, 0, -6), aF: am(.84, .30, 'open', -1, -10), aB: am(-.30, .70, 'relax', 1, 30), fr: 4 }),
      X(STAND, { turn: .6, lean: 21, root: [.12, -.95], head: { tilt: 18, dx: .06 }, expr: 'longing', lB: lg(-.40, -.04, 40), lF: lg(.34, 0, -6), aF: am(.98, .22, 'point', -1, -6), aB: am(-.36, .62, 'open', 1, 40), fr: 8 })] },
    retreat: { loop: false, hold: 2, hero: 1, keys: [
      // pure recoil (fixed in rig v2): the smear carries the arm back along its arc to the hip; nothing comes up to the chin
      X(STAND, { turn: .5, skew: -8, lean: -8, root: [-.02, -.95], expr: 'guilty', head: { tilt: 6, dx: -.04 }, lB: lg(-.34, 0, -6), lF: lg(.16, -.03, 12),
        aF: am(.26, .86, 'open', -1, 6, 'front', { splay: 1.25 }), aB: am(-.26, .82, 'relax', 1, 26, 'back'), smear: [{ limb: 'aF', from: [.98, .22], via: [.76, .66], type: 'multi', n: 2 }], fr: 1 }),
      X(STAND, { turn: .4, lean: -9, bend: -6, root: [-.08, -.95], shrug: .12, expr: 'guilty', head: { tilt: 12, dx: -.05 }, lB: lg(-.40, 0, -4), lF: lg(-.02, 0, 4),
        aF: am(.0, .93, 'fist', 1, 10, 'front', { up: -.08 }), aB: am(-.16, .90, 'relax', -1, 8, 'back'), fr: 4 }),
      X(STAND, { turn: .35, lean: -3, root: [-.10, -.955], shrug: .3, expr: 'guilty', head: { tilt: 16, dx: -.04 }, lB: lg(-.38, 0, -4), lF: lg(-.04, 0, 4), aF: am(.06, .62, 'pocket', 1), aB: am(-.10, .93, 'relax', -1, 4), fr: 8 })] },
    shoe_on: { loop: true, hold: 4, keys: [
      { turn: .7, root: [-.02, -.955], lean: 34, arch: .1, head: { tilt: 22 }, expr: 'meh', lF: lg(-.02, 0, 0), lB: lg(.16, -.30, -8, 1, { k: [.30, -.56] }),
        aF: { ft: 'B', fo: [-.34, -.12], s: 'grip', b: 1, r: -70, z: 'front' }, aB: am(-.40, .52, 'open', 1, 30, 'back') },
      { turn: .7, root: [-.03, -.955], lean: 30, arch: .1, head: { tilt: 20 }, expr: 'meh', lF: lg(-.02, 0, 6), lB: lg(.14, -.27, -4, 1, { k: [.28, -.54] }),
        aF: { ft: 'B', fo: [-.32, -.16], s: 'grip', b: 1, r: -70, z: 'front' }, aB: am(-.46, .40, 'open', 1, 40, 'back') }] },
    // moves the calendar appointment along, square by square (cheerfully)
    push: { loop: true, hold: 3, keys: [
      X(STAND, { turn: .9, lean: 16, root: [.04, -.93], ptilt: 0, tilt: 0, head: { tilt: 2 }, expr: 'hopeful', lB: lg(-.42, 0, 30), lF: lg(.22, 0, 0), aF: am(.96, .04, 'palm', -1, -84), aB: am(.72, .14, 'palm', -1, -80, 'back') }),
      X(STAND, { turn: .9, lean: 18, root: [.10, -.92], ptilt: 0, tilt: 0, head: { tilt: 0 }, expr: 'hopeful', lB: lg(-.32, 0, 20), lF: lg(.38, -.03, -10), aF: am(.98, .02, 'palm', -1, -86), aB: am(.76, .12, 'palm', -1, -82, 'back') }),
      X(STAND, { turn: .9, lean: 14, root: [.14, -.93], ptilt: 0, tilt: 0, head: { tilt: 4 }, expr: 'polite', lB: lg(-.20, 0, 6), lF: lg(.40, 0, 0), aF: am(.96, .06, 'palm', -1, -84), aB: am(.70, .16, 'palm', -1, -80, 'back') })] },
    wedged: { loop: true, hold: 5, keys: [
      { turn: .08, root: [0, -.95], lean: 0, shrug: .2, head: { tilt: 8, nl: .5, dx: -.03 }, expr: 'guilty', lB: lg(-.04, 0, 4), lF: lg(.04, 0, -4),
        aB: am(.02, .93, 'open', 1, -6), aF: am(-.02, .93, 'open', -1, 6) },
      { turn: .08, root: [.01, -.95], lean: 2, shrug: .25, head: { tilt: 12, nl: .4, dx: .03 }, expr: 'guilty', lB: lg(-.04, 0, 4), lF: lg(.04, 0, -4),
        aB: am(.02, .92, 'open', 1, -8), aF: am(-.02, .92, 'open', -1, 8) }] },
    // the Tuesday: sit and lace the yellow pair (seated; pass opts.seat), then the calm walk out
    sit_lace: { loop: true, hold: 4, keys: [
      X(SB, { turn: .45, lean: 38, arch: .14, head: { tilt: 30, dx: .04 }, expr: 'calm', lF: lg(.20, 0, 0, 1), lB: lg(.48, 0, -4, 1, { r: .7 }),
        aF: { ft: 'B', fo: [.18, -.42], s: 'grip', b: 1, r: -30, z: 'front' }, aB: { ft: 'B', fo: [.06, -.52], s: 'grip', b: 1, r: -20, z: 'back' } }),
      X(SB, { turn: .45, lean: 36, arch: .14, head: { tilt: 28, dx: .04 }, expr: 'calm', lF: lg(.20, 0, 0, 1), lB: lg(.48, 0, -4, 1, { r: .7 }),
        aF: { ft: 'B', fo: [.36, -.62], s: 'grip', b: 1, r: -50, z: 'front' }, aB: { ft: 'B', fo: [-.10, -.66], s: 'grip', b: 1, r: -10, z: 'back' } }),
      X(SB, { turn: .45, lean: 32, arch: .12, head: { tilt: 24, dx: .04 }, expr: 'calm', lF: lg(.20, 0, 0, 1), lB: lg(.48, 0, -4, 1, { r: .7 }),
        aF: { ft: 'B', fo: [.52, -.86], s: 'fist', b: 1, r: -70, z: 'front' }, aB: { ft: 'B', fo: [-.26, -.86], s: 'fist', b: 1, r: 0, z: 'back' } })] },
    stroll: { loop: true, hold: 1, stride: .2, keys: POSES.walk.keys.map(k => X(k, { lean: 2, expr: 'calm', head: { tilt: -1 } })) },
    lift_pair: { loop: true, hold: 8, keys: [X(STAND, { turn: .45, lean: 4, head: { tilt: 14, dx: .04 }, expr: 'calm', lB: lg(-.18, 0, -2), lF: lg(.16, 0, 4), aF: am(.42, .30, 'grip', -1, -40), aB: am(.34, .36, 'grip', -1, -30, 'back') })] },
    plan: { loop: true, hold: 8, keys: [X(STAND, { turn: .35, lean: -4, head: { tilt: -14, dx: .02 }, expr: 'hopeful', aF: { at: 'chin', ao: [.1, .5], s: 'point', b: 1, r: -95, z: 'front' }, aB: am(.12, .50, 'fist', 1, 150) })] },
    // the guard
    guard_stand: { loop: true, hold: 10, keys: [GD, X(GD, { head: { tilt: -17 } })] },
    hat_fix: { loop: false, hold: 2, hero: 2, keys: [
      X(GD, { hatTilt: 9, expr: 'deadpan', aF: am(.10, .60, 'relax', 1, 20), fr: 4 }),
      X(GD, { hatTilt: 9, expr: 'fussy', aF: HAT(-10), fr: 2 }),
      X(GD, { hatTilt: 4, expr: 'fussy', head: { tilt: -10 }, aF: HAT(0), fr: 2 }),
      X(GD, { hatTilt: 0, expr: 'fussy', head: { tilt: -12 }, aF: HAT(8), fr: 2 }),
      X(GD, { hatTilt: 0, expr: 'proud', head: { tilt: -18 }, fr: 8 })] },
    heel_click: { loop: false, hold: 2, hero: 2, keys: [
      X(GD, { root: [0, -.90], sq: [1.05, .95], expr: 'deadpan', fr: 2 }),
      X(GD, { root: [0, -.97], air: .06, lB: lg(.0, -.10, -24, 1), lF: lg(.02, -.10, 24, 1), expr: 'proud', fr: 1 }),
      X(GD, { root: [0, -.98], air: .14, lB: lg(.01, -.16, -30, 1), lF: lg(.02, -.16, 30, 1), expr: 'proud', fr: 2 }),
      X(GD, { root: [0, -.92], sq: [1.04, .96], expr: 'proud', fr: 1 }),
      X(GD, { expr: 'proud', head: { tilt: -18 }, fr: 8 })] },
    // the guard's working arm (F, his left) passes BEHIND the chest in these gags, so his badge stays in view
    rope: { loop: true, hold: 4, keys: [
      X(GD, { turn: .75, lean: 32, arch: .1, root: [-.02, -.93], head: { tilt: 14 }, expr: 'fussy', lB: lg(-.22, 0, 0), lF: lg(.20, 0, 0), aF: am(.62, .52, 'grip', -1, -50, 'back'), aB: am(.56, .58, 'grip', -1, -40) }),
      X(GD, { turn: .75, lean: 36, arch: .1, root: [-.02, -.92], head: { tilt: 16 }, expr: 'fussy', lB: lg(-.22, 0, 0), lF: lg(.20, 0, 0), aF: am(.60, .66, 'grip', -1, -60, 'back'), aB: am(.54, .70, 'grip', -1, -50) })] },
    usher: { loop: true, hold: 2, keys: [
      X(GD, { lean: 2, lB: lg(-.18, 0, 0), lF: lg(.20, -.03, -6), aF: am(.46, .30, 'palm', -1, -70, 'back'), expr: 'deadpan' }),
      X(GD, { lean: 4, lB: lg(-.10, -.04, 14), lF: lg(.10, 0, 0), aF: am(.86, .06, 'palm', -1, -50, 'back'), smear: [{ limb: 'aF', from: [.46, .30] }], expr: 'deadpan' }),
      X(GD, { lean: 2, lB: lg(.18, -.03, -6), lF: lg(-.18, 0, 0), aF: am(.80, -.04, 'palm', -1, -40, 'back'), expr: 'deadpan' }),
      X(GD, { lean: 4, lB: lg(.10, 0, 0), lF: lg(-.10, -.04, 14), aF: am(.50, .26, 'palm', -1, -70, 'back'), smear: [{ limb: 'aF', from: [.80, -.04] }], expr: 'deadpan' })] },
    stamp: { loop: false, hold: 2, hero: 3, keys: [
      X(GD, { holdF: 'stamp', lean: -12, aF: am(.36, -.66, 'grip', 1, 200, 'back'), expr: 'fussy', fr: 4 }),
      X(GD, { holdF: 'stamp', lean: 10, aF: am(.70, .30, 'grip', -1, 60, 'back'), smear: [{ limb: 'aF', from: [.36, -.66] }], expr: 'deadpan', fr: 1 }),
      X(GD, { holdF: 'stamp', lean: 12, sq: [1.04, .96], root: [0, -.94], aF: am(.72, .36, 'grip', -1, 66, 'back'), expr: 'proud', fr: 2 }),
      X(GD, { holdF: 'stamp', lean: 4, aF: am(.62, .14, 'grip', -1, 70, 'back'), expr: 'proud', fr: 8 })] },
    trolley: { loop: true, hold: 1, stride: .14, keys: POSES.walk.keys.map(k => X(k, { lean: 14, turn: .8, head: { tilt: -10 }, expr: 'proud',
      aF: am(.56, .46, 'grip', -1, -20, 'back'), aB: am(.58, .48, 'grip', -1, -20, 'back') })) },
    place: { loop: false, hold: 3, hero: 2, keys: [
      X(GD, { holdF: 'plate', lean: -4, head: { tilt: 10 }, aF: am(.56, .42, 'palm', 1, -80, 'front', { hs: 'palm' }), aB: am(.48, .46, 'palm', 1, -80, 'back'), expr: 'fussy', fr: 4 }),
      // up on tiptoe: the glass is above his head, so both arms go up behind it and the face stays clear
      X(GD, { holdF: 'plate', lean: -6, head: { tilt: -30 }, root: [.02, -1.0], lB: lg(-.06, -.05, 40), lF: lg(.08, -.05, 40), aF: am(.40, -.80, 'palm', 1, -80, 'back', { hs: 'palm' }), aB: am(.32, -.80, 'palm', 1, -80, 'back'), expr: 'fussy', fr: 4 }),
      X(GD, { holdF: 'plate', lean: -4, head: { tilt: -26 }, root: [.02, -.99], lB: lg(-.06, -.03, 24), lF: lg(.08, -.03, 24), aF: am(.40, -.78, 'palm', 1, -80, 'back', { hs: 'palm' }), aB: am(.32, -.78, 'palm', 1, -80, 'back'), expr: 'proud', fr: 8 })] },
    look_up: { loop: true, hold: 10, keys: [
      X(GD, { hatTilt: 6, head: { tilt: -34 }, expr: 'wistful', aF: HAT(10) }),
      X(GD, { hatTilt: 6, head: { tilt: -30 }, expr: 'wistful' })] },
    // Future Sam on the cloud (seated: pass opts.seat as the cloud-top anchor {x, y, floor: far below} so his legs dangle)
    cloud_sit: { loop: true, hold: 10, keys: [FS, X(FS, { lF: { sw: .02 }, lB: { sw: .02 }, head: { tilt: -6 } })] },
    sip: { loop: true, hold: 10, keys: [X(FS, { holdF: 'teacup', lean: -2, head: { tilt: -10 }, expr: 'serene', aF: am(.36, -.02, 'grip', -1, -80, 'front', { cupTilt: -14 }) })] },
    sign: { loop: true, hold: 3, keys: [
      X(FS, { holdF: 'card', holdB: 'pen', lean: 10, head: { tilt: 24 }, expr: 'happy', aF: am(.40, .30, 'grip', 1, -50), aB: am(.56, .30, 'grip', -1, 70, 'front') }),
      X(FS, { holdF: 'card', holdB: 'pen', lean: 10, head: { tilt: 24 }, expr: 'happy', aF: am(.40, .30, 'grip', 1, -50), aB: am(.60, .34, 'grip', -1, 76, 'front') })] },
    pour: { loop: false, hold: 3, hero: 2, keys: [
      X(FS, { holdF: 'teacup', holdB: 'teapot', lean: 0, head: { tilt: 10 }, expr: 'serene', aF: am(.40, .48, 'grip', -1, -80, 'front'), aB: am(.80, .06, 'grip', -1, -20, 'back', { potTilt: 8, spout: -1 }), fr: 6 }),
      X(FS, { holdF: 'teacup', holdB: 'teapot', lean: 2, head: { tilt: 12 }, expr: 'serene', aF: am(.40, .48, 'grip', -1, -80, 'front'), aB: am(.80, .06, 'grip', -1, -20, 'back', { potTilt: 34, spout: -1 }), fr: 6 }),
      X(FS, { holdF: 'teacup', holdB: 'teapot', lean: 2, head: { tilt: 0, front: 1 }, expr: 'deadpan', aF: am(.40, .48, 'grip', -1, -80, 'front'), aB: am(.80, .06, 'grip', -1, -20, 'back', { potTilt: 34, spout: -1 }), fr: 18 }),
      X(FS, { holdF: 'teacup', holdB: 'teapot', lean: 2, head: { tilt: 12 }, expr: 'serene', aF: am(.40, .48, 'grip', -1, -80, 'front'), aB: am(.80, .06, 'grip', -1, -20, 'back', { potTilt: 34, spout: -1 }), fr: 6 })] }
  };
  Object.assign(POSES, EP_POSES);

  // ------------------------------------------------------------------ rig v2: the pilot's performances (00:00-00:45)
  // Keys may use the v2 fields: tst (torso stretch), bend (spine curve, deg), skew (shear, deg), aX.lead / aX.up
  // (a shoulder that leads / rises alone), aX.st (arm stretch), aX.hk / aX.splay / aX.fing (hand size, finger splay,
  // finger length), smear {type: 'multi' | 'stretch' | 'brush'}. `ones: n` puts a drawing on 1s (n frames at 24 fps);
  // `settle: 1` marks the hold. follow: true turns on the cloth follow-through (hem, tails, sleeves, flaps, kepi).
  const V2 = {};
  const V2_NAMES = [];
  const aX = (base, x2) => Object.assign({}, base, x2);
  // ---- Sam
  const SAM0 = X(STAND, { turn: .4, root: [0, -.955], lean: 0, ptilt: 4, tilt: -2, head: { tilt: 8, dx: .03 }, expr: 'longing',
    lB: lg(-.26, 0, -2), lF: lg(.20, 0, 4), aF: am(.06, .93, 'relax', -1, 4), aB: am(-.10, .93, 'relax', -1, 4) });
  // SAM1, the straighter idle: knees straight (root -.985, feet under the hips), the shoulders tucked into the vest
  // (tuck .7), both hands hanging against it, the far arm behind the body.
  const SAM1 = X(STAND, { turn: .3, root: [0, -.985], lean: 0, ptilt: 2, tilt: -1, tuck: .7, head: { tilt: 6, dx: .03 }, expr: 'neutral',
    lB: lg(-.13, 0, -2), lF: lg(.11, 0, 3), aF: am(-.02, .95, 'relax', -1, 2), aB: am(-.05, .95, 'relax', -1, 2, 'back') });
  const RCH = { turn: .6, expr: 'longing', aB: am(-.40, .60, 'relax', 1, 44, 'back') };
  // Ep01 full production: SAMU, SAM0 on stand_v2's upright posture (SAM1: root -.985, feet under the hips, tuck .7, the
  // far arm behind). The fold's stance (hesitate_v2), think_v2 and reach_v2's opening drawings stand on it.
  const SAMU = X(SAM1, { turn: .4, ptilt: 4, tilt: -2, head: { tilt: 8, dx: .03 }, expr: 'longing',
    aF: am(.0, .95, 'relax', -1, 3), aB: am(-.05, .95, 'relax', -1, 2, 'back') });
  V2.reach_v2 = { loop: false, follow: true, hero: 5, keys: [
    X(SAMU, { fr: 4 }),                                                                                          // eyes on the shoes
    X(SAMU, { root: [-.02, -.976], lean: -4, tst: .97, shrug: .08, tuck: .55, head: { tilt: 10, dx: .02 }, lB: lg(-.15, 0, -5), lF: lg(.11, 0, 4),
      aF: am(.0, .93, 'relax', -1, 8), fr: 3 }),                                                                  // sinks back: anticipation
    X(SAM0, { turn: .5, root: [.05, -.962], lean: 8, bend: 4, tst: 1.03, tuck: .35, head: { tilt: 14, dx: .05 }, lB: lg(-.26, 0, 10), lF: lg(.22, 0, -2),
      aF: am(.56, .44, 'open', -1, -12, 'front', { lead: .3, up: .15 }), aB: am(-.20, .84, 'relax', 1, 20, 'back'), fr: 2 }),     // the shoulder goes first
    X(SAM0, X(RCH, { root: [.10, -.96], lean: 15, bend: 9, tst: 1.09, head: { tilt: 11, dx: .08 }, lB: lg(-.40, -.03, 30), lF: lg(.32, 0, -6),
      aF: am(.90, .20, 'open', -1, -8, 'front', { lead: .55, up: .14, st: .14, hk: 1.15, splay: 1.35, fing: 1.12 }), fr: 2 })),
    X(SAM0, X(RCH, { root: [.13, -.97], lean: 19, bend: 13, tst: 1.14, head: { tilt: 8, dx: .10 }, lB: lg(-.46, -.07, 50), lF: lg(.34, 0, -6),
      aF: am(1.0, .14, 'open', -1, -6, 'front', { lead: .7, up: .18, st: .22, hk: 1.3, splay: 1.7, fing: 1.25 }), aB: am(-.46, .54, 'open', 1, 52, 'back'), fr: 1 })),   // extreme
    X(SAM0, X(RCH, { root: [.12, -.965], lean: 17, bend: 11, tst: 1.11, head: { tilt: 9, dx: .10 }, lB: lg(-.44, -.06, 46), lF: lg(.34, 0, -6),
      aF: am(.97, .16, 'open', -1, -6, 'front', { lead: .62, up: .16, st: .18, hk: 1.25, splay: 1.5, fing: 1.2 }), fr: 6, settle: 1 })),   // a hand short: hold
    X(SAM0, X(RCH, { root: [.12, -.965], lean: 17, bend: 11, tst: 1.11, head: { tilt: 11, dx: .10 }, lB: lg(-.44, -.06, 46), lF: lg(.34, 0, -6),
      aF: am(.96, .17, 'palm', -1, -2, 'front', { lead: .6, up: .15, st: .17, hk: 1.22, splay: 1.25, fing: 1.12 }), fr: 6, settle: 1 }))] };   // the fingers hover
  // the snap retreat, on 1s: two smear drawings (multiples, then a brush trail) carry the arm back along its arc to the
  // hip; the body recoils past rest, overshoots forward, settles guilty. Pure recoil: nothing comes up to the chin.
  V2.retreat_v2 = { loop: false, follow: true, after: 'reach_v2', hero: 2, keys: [
    X(SAM0, { turn: .5, skew: -10, root: [.03, -.955], lean: -4, bend: -6, tst: .95, head: { tilt: 6, dx: -.04 }, expr: 'guilty', lB: lg(-.36, 0, -4), lF: lg(.24, -.03, 10),
      aF: am(.30, .84, 'open', -1, 6, 'front', { splay: 1.3 }), aB: am(-.30, .80, 'relax', 1, 30, 'back'),
      smear: [{ limb: 'aF', from: [.97, .16], via: [.80, .64], type: 'multi', n: 2 }], ones: 1 }),
    X(SAM0, { turn: .45, skew: -5, root: [-.04, -.95], lean: -10, bend: -8, tst: .97, head: { tilt: 10, dx: -.05 }, expr: 'guilty', lB: lg(-.40, 0, -6), lF: lg(.12, -.02, 8),
      aF: am(.06, .92, 'fist', 1, 14), aB: am(-.24, .84, 'relax', 1, 20, 'back'), smear: [{ limb: 'aF', from: [.84, .52], via: [.56, .90], type: 'brush', n: 7 }], ones: 1 }),
    X(SAM0, { turn: .4, skew: -2, root: [-.07, -.95], lean: -12, bend: -8, shrug: .12, head: { tilt: 13, dx: -.06 }, expr: 'guilty', lB: lg(-.42, 0, -6), lF: lg(.04, 0, 4),
      aF: am(-.04, .93, 'fist', 1, 10, 'front', { up: -.1 }), aB: am(-.18, .88, 'relax', -1, 10, 'back'), ones: 2 }),   // recoil, past rest
    X(SAM0, { turn: .38, root: [-.05, -.957], lean: -2, bend: 2, shrug: .08, tuck: .4, head: { tilt: 16, dx: -.03 }, expr: 'guilty', lB: lg(-.40, 0, -4), lF: lg(.00, 0, 4),
      aF: am(.02, .94, 'relax', -1, 6), aB: am(-.08, .93, 'relax', -1, 6, 'back'), ones: 2 }),                          // overshoot forward
    X(SAM0, { turn: .35, root: [-.06, -.958], lean: -5, bend: -2, shrug: .12, tuck: .6, head: { tilt: 15, dx: -.03 }, expr: 'guilty', lB: lg(-.40, 0, -4), lF: lg(-.02, 0, 4),
      aF: am(.02, .95, 'relax', -1, 4), aB: am(-.06, .95, 'relax', -1, 3, 'back'), fr: 2 }),
    X(SAM0, { turn: .35, root: [-.06, -.958], lean: -4, bend: -2, shrug: .1, tuck: .6, head: { tilt: 17, dx: -.04 }, expr: 'guilty', lB: lg(-.40, 0, -4), lF: lg(-.02, 0, 4),
      aF: am(.02, .95, 'relax', -1, 5), aB: am(-.06, .95, 'relax', -1, 3, 'back'), fr: 8, settle: 1 })] };
  // the battered pair goes on: unhappy but resigned. A sigh, the weight shifts onto one foot, two tugs at the heel
  // with a wobble between, a stomp, the weight drops back. (Shoes on feet: opts.shoes 'battered'.)
  const SHO = { turn: .7, expr: 'meh', head: { tilt: 24 }, aB: am(-.36, .60, 'open', 1, 30, 'back') };
  V2.shoe_on_v2 = { loop: false, follow: true, after: 'retreat_v2', hero: 2, keys: [
    X(SAM0, { turn: .5, root: [0, -.95], lean: 4, shrug: -.25, head: { tilt: 26, dx: .04 }, expr: 'meh', lB: lg(-.22, 0, -2), lF: lg(.18, 0, 4),
      aF: am(.04, .93, 'relax', -1, 4), aB: am(-.08, .93, 'relax', -1, 4), fr: 4 }),                                  // the sigh: shoulders drop
    X(SAM0, X(SHO, { root: [.03, -.955], ptilt: 8, lean: 22, bend: 8, lF: lg(.04, 0, 0), lB: lg(.12, -.20, -10, 1, { k: [.28, -.46] }),
      aF: { ft: 'B', fo: [-.30, -.24], s: 'open', b: 1, r: -60, z: 'front' }, fr: 3 })),                               // weight onto one foot
    X(SAM0, X(SHO, { root: [.03, -.955], ptilt: 8, lean: 32, bend: 10, tst: .95, head: { tilt: 22 }, lF: lg(.04, 0, 0), lB: lg(.16, -.30, -8, 1, { k: [.30, -.56] }),
      aF: { ft: 'B', fo: [-.34, -.12], s: 'grip', b: 1, r: -70, z: 'front' }, aB: am(-.50, .34, 'open', 1, 40, 'back'), fr: 2 })),   // tug
    X(SAM0, X(SHO, { root: [-.01, -.955], ptilt: 4, lean: 27, bend: 6, skew: -3, head: { tilt: 18 }, lF: lg(.02, 0, -6), lB: lg(.12, -.27, -4, 1, { k: [.27, -.54] }),
      aF: { ft: 'B', fo: [-.32, -.14], s: 'grip', b: 1, r: -70, z: 'front' }, aB: am(-.56, .12, 'open', 1, 60, 'back', { up: .3 }), fr: 2 })),   // wobble
    X(SAM0, X(SHO, { root: [.03, -.95], ptilt: 8, lean: 34, bend: 10, tst: .93, head: { tilt: 22 }, lF: lg(.04, 0, 0), lB: lg(.16, -.28, -8, 1, { k: [.30, -.54] }),
      aF: { ft: 'B', fo: [-.30, -.02], s: 'grip', b: 1, r: -80, z: 'front' }, aB: am(-.48, .38, 'open', 1, 40, 'back'), ones: 2 })),   // heel in
    X(SAM0, { turn: .55, root: [.0, -.95], sq: [1.04, .96], lean: 10, bend: 2, shrug: -.1, head: { tilt: 22, dx: .03 }, expr: 'meh', lB: lg(-.18, 0, 0), lF: lg(.20, 0, 4),
      aF: am(.10, .84, 'relax', -1, 10), aB: am(-.14, .88, 'relax', -1, 10), fr: 2 }),                                 // stomp
    X(SAM0, { turn: .45, root: [-.02, -.955], ptilt: -5, tilt: 3, lean: 2, shrug: -.3, head: { tilt: 22, dx: .03 }, expr: 'meh', lB: lg(-.24, 0, -2), lF: lg(.20, -.01, 8),
      aF: am(.06, .93, 'relax', -1, 6), aB: am(-.10, .93, 'relax', -1, 4), fr: 8, settle: 1 })] };                // resigned
  // hesitation: weight shifts side to side, the shoulders uneven (a loop on 2s)
  // (Ep01 full production: on SAMU, stand_v2's upright posture: the weight rocks from hip to hip over feet under the hips)
  V2.hesitate_v2 = { loop: true, follow: true, keys: [
    X(SAMU, { turn: .35, root: [-.018, -.981], ptilt: -6, tilt: 4, lean: -2, bend: -1, head: { tilt: 8, dx: .02 }, lB: lg(-.14, 0, -3), lF: lg(.11, -.012, 7),
      aF: am(.02, .95, 'relax', -1, 5), aB: am(-.05, .95, 'relax', -1, 3, 'back', { up: .15 }), fr: 3 }),
    X(SAMU, { turn: .38, root: [.004, -.985], ptilt: 0, tilt: 0, lean: 1, head: { tilt: 10, dx: .03 }, aF: am(.02, .95, 'relax', -1, 4), fr: 2 }),
    X(SAMU, { turn: .42, root: [.024, -.981], ptilt: 7, tilt: -4, lean: 3, bend: 2, head: { tilt: 12, dx: .05 }, lB: lg(-.15, -.012, 8), lF: lg(.11, 0, -1),
      aF: am(.04, .94, 'relax', -1, 5, 'front', { up: .15 }), fr: 3 }),
    X(SAMU, { turn: .38, root: [.004, -.985], ptilt: 0, tilt: 0, lean: 1, head: { tilt: 10, dx: .03 }, fr: 2 })] };

  // ---- pilot revision 2: Sam thinks with his body, the card gags, the pair goes on (local +x = toward the box)
  V2.stand_v2 = { loop: true, keys: [X(SAM1, { fr: 12 }), X(SAM1, { root: [0, -.988], tst: 1.012, head: { tilt: 5, dx: .03 }, fr: 12 })] };
  // think_v2: 140 frames from the fold landing (00:18.75) to reach_v2 (00:24.58), in socks. Beats, in frames from
  // its start: glance 18 (1s), the look held, away 36 (1s) as if he hadn't, an innocent hold with his hands behind
  // his back, heel-to-toe rocks 58-97, the vest tug 98 (1s), a sidelong second look 108, the lean 120, the catch
  // 131 (1s), and reach_v2's drawing 0 (SAM0) from 136. Drawing 0 is hesitate_v2's drawing 0 (as the fold left him).
  // Ep01 full production: every drawing on SAM1's feet (under the hips) and its upright root; TKF/TKF2 are SAM1's feet now
  const TKF = { lB: lg(-.13, 0, -2), lF: lg(.11, 0, 3) }, TKF2 = TKF;
  const TK = X(SAM1, X(TKF, { turn: .35, root: [-.005, -.985] }));
  const BEHIND = { aF: am(-.14, .84, 'fist', 1, 30, 'back'), aB: am(-.18, .82, 'fist', 1, 30, 'back') };   // hands clasped behind
  const ROCKUP = (k, x2) => X(k, X({ root: [k.root[0] + .01, -1.0], lB: { a: 16 }, lF: { a: 18 } }, x2 || {}));
  const ROCKBK = (k, x2) => X(k, X({ root: [k.root[0] - .01, -.976], lean: -3, lB: { a: -10 }, lF: { a: -12 } }, x2 || {}));
  const BEHIND2 = { aF: am(.12, .84, 'fist', 1, 30, 'back'), aB: am(.05, .82, 'fist', 1, 30, 'back') };   // clasped at the small of the back (v2 fix: aF x .12, was -.18:
  // the near forearm now shows going round behind the hip, not an empty sleeve stump over the vest)
  const INNO = X(TK, X(BEHIND2, { turn: .3, shrug: .2, expr: 'polite', head: { front: 1, tilt: -8 } }));
  const INNO2 = X(TK, X(BEHIND2, X(TKF2, { turn: .3, root: [-.005, -.985], shrug: .12, expr: 'polite', head: { front: 1, tilt: -4 } })));
  V2.think_v2 = { loop: false, follow: true, after: 'hesitate_v2', hero: 21, keys: [
    X(V2.hesitate_v2.keys[0], { fr: 4 }),                                                                         // as the fold left him
    X(TK, { head: { tilt: 4, dx: .02 }, aF: am(.0, .95, 'relax', -1, 3), fr: 5 }),                               // straightens up
    X(TK, { expr: 'notice', head: { tilt: 7, dx: .02 }, aF: am(.0, .95, 'relax', -1, 3), ones: 2 }),             // a glance at the box
    X(TK, { expr: 'longing', lean: 2, shrug: .05, head: { tilt: 10, dx: .04 }, aF: am(.02, .95, 'relax', -1, 3), fr: 5 }),   // the look
    X(TK, { expr: 'longing', lean: 4, bend: 2, shrug: .06, head: { tilt: 11, dx: .055 }, aF: am(.05, .94, 'relax', -1, 4), fr: 3 }),   // ... drifts in
    X(TK, { turn: .2, skew: 4, shrug: .15, expr: 'o', head: { front: .5, tilt: -10, dx: -.02 }, aF: am(-.12, .88, 'fist', 1, 20, 'back'), aB: am(.0, .86, 'fist', 1, 20, 'back'), ones: 2 }),   // away (1s)
    X(INNO, { shrug: .28, head: { tilt: -11 }, ones: 2 }),                                                        // overshoot: as if he hadn't
    X(INNO, { fr: 6 }),
    X(INNO, { shrug: .12, head: { tilt: -5, dx: .015 }, expr: 'calm', fr: 3 }),
    ROCKUP(INNO2, { fr: 2 }), X(INNO2, { fr: 2 }), ROCKBK(INNO2, { fr: 3 }), X(INNO2, { fr: 2 }),                // heel-to-toe
    ROCKUP(INNO2, { root: [.005, -1.004], lB: { f: [-.13, -.012] }, head: { tilt: -7 }, fr: 2 }), X(INNO2, { fr: 2 }),
    ROCKBK(INNO2, { lean: -5, head: { tilt: -1 }, aF: am(.10, .80, 'fist', 1, 30, 'back'), fr: 3 }),                // (v2 fix: aF x .10, was -.20)
    X(INNO2, { shrug: .05, head: { tilt: 6, front: 1 }, expr: 'calm', aF: am(.16, .93, 'relax', -1, 4), aB: am(-.06, .93, 'relax', -1, 4, 'back'), fr: 4 }),   // hands back (v2 fix: aF x .16, was .04: it hangs beside the vest, not down across it)
    X(INNO2, { shrug: .25, expr: 'polite', head: { tilt: 14, front: 1 }, aF: am(.04, .62, 'grip', 1, -30), aB: am(.04, .66, 'grip', 1, 30, 'back'), fr: 2 }),   // hands to the hem (v2 fix: aF h [.04, .62], was [.16, .66]: the fist on the hem)
    X(INNO2, { root: [-.005, -.975], shrug: -.15, tst: .97, expr: 'polite', head: { tilt: 18, front: 1 }, aF: am(.04, .64, 'grip', 1, -24), aB: am(.04, .74, 'grip', 1, 26, 'back'), ones: 2 }),   // tug (1s) (v2 fix: aF h [.04, .64], was [.16, .74]: stays on the hem)
    X(INNO2, { tst: 1.01, shrug: .05, expr: 'polite', head: { tilt: 8, front: 1 }, aF: am(.22, .93, 'relax', -1, 5), aB: am(-.04, .92, 'relax', -1, 4, 'back'), fr: 2 }),   // (v2 fix: aF x .22, was .06; v2.1: h y .93 r 5, was .90 / 6: the elbow bent the rolled cuff into a round flare)
    X(INNO2, { turn: .3, expr: 'guilty', shrug: .1, head: { front: 1, tilt: 6, dx: .01 }, aF: am(.24, .94, 'relax', -1, 4), aB: am(-.05, .94, 'relax', -1, 3, 'back'), fr: 3 }),   // sidelong (v2 fix: aF x .24, was .03)
    X(TK, X(TKF2, { turn: .38, expr: 'longing', head: { tilt: 10, dx: .04 }, aF: am(.04, .94, 'relax', -1, 4), fr: 3 })),                // the second look
    X(TK, X(TKF2, { turn: .4, root: [.025, -.98], lean: 7, bend: 3, expr: 'longing', head: { tilt: 12, dx: .05 }, aF: am(.08, .92, 'relax', -1, 4), fr: 3 })),   // leans ...
    X(TK, X(TKF2, { turn: .42, root: [.045, -.975], lean: 12, bend: 6, tst: 1.03, expr: 'longing', head: { tilt: 14, dx: .07 }, lB: { f: [-.13, -.01], a: 12 }, aF: am(.18, .84, 'relax', -1, -8), ones: 5 })),
    X(TK, X(TKF2, { turn: .4, root: [-.025, -.978], lean: -9, bend: -5, skew: -6, shrug: .35, expr: 'o', head: { tilt: -2, dx: -.04 }, lF: { f: [.11, -.01], a: -8 }, aF: am(.0, .93, 'fist', 1, 8), aB: am(-.06, .92, 'relax', -1, 4, 'back'), ones: 2 })),   // catches himself (1s)
    X(TK, X(TKF2, { turn: .4, root: [-.015, -.982], lean: -4, bend: -2, shrug: .28, expr: 'guilty', head: { tilt: 6, dx: -.02 }, aF: am(.03, .94, 'relax', -1, 4), aB: am(-.05, .94, 'relax', -1, 4, 'back'), ones: 3 })),
    X(SAMU, { fr: 2 })] };                                                                                        // = reach_v2 drawing 0
  // shoe_on_v3: the battered pair goes on from the socks. The pair rests at World's L.rest (POPW wardrobe battered:
  // 'resting'): SAM_PAIR, just behind him. He sighs, backs into it with his eyes still on the box, toe in, heel tug,
  // stomp, works the other foot in, and drops into SAM1 at SAM_PAIR_AFTER (root .65 L behind where he began).
  // Per-foot states in the keys (feet: {B, F}) and the pair left on the floor (pair: 'BF' | 'B' | '').
  const SOx = (x2) => X(SAM1, X({ turn: .4, expr: 'meh', shrug: -.15 }, x2));
  V2.shoe_on_v3 = { loop: false, follow: true, after: 'retreat_v2', hero: 3, keys: [
    SOx({ root: [-.06, -.95], lean: 3, tst: .97, shrug: -.32, tuck: .4, head: { tilt: 24, dx: .02 }, lB: lg(-.40, 0, -4), lF: lg(-.02, 0, 4),
      aF: am(.05, .95, 'relax', -1, 4), aB: am(-.10, .95, 'relax', -1, 4), feet: { B: 'socks', F: 'socks' }, pair: 'BF', fr: 4 }),          // the sigh
    SOx({ root: [-.24, -.955], lean: -6, bend: -3, head: { tilt: 10, dx: -.02 }, lB: lg(-.40, 0, -6), lF: lg(-.56, -.12, 28, 1, { k: [-.36, -.50] }),
      aF: am(.20, .86, 'relax', -1, -6), aB: am(-.30, .82, 'open', 1, 30, 'back'), feet: { B: 'socks', F: 'socks' }, pair: 'BF', fol: .35, fr: 3 }),   // backs up, eyes on the box
    SOx({ root: [-.56, -.958], lean: 2, head: { tilt: 26, dx: .0 }, lB: lg(-.34, 0, -4), lF: lg(-.74, .03, 3),
      aF: am(.10, .88, 'relax', -1, 4), aB: am(-.16, .88, 'relax', -1, 4, 'back'), feet: { B: 'socks', F: 'battered_half' }, pair: 'B', fol: .35, fr: 3 }),   // toe in (v2.1: and draws the near shoe out of the pair, forward and nearer: lF (-.74, .03), was (-.862, -.008); lB -.34, was -.36)
    SOx({ root: [-.42, -.955], ptilt: 8, lean: 30, bend: 10, tst: .95, head: { tilt: 22 }, lB: lg(-.32, 0, 0), lF: lg(-.28, -.30, -8, 1, { k: [-.14, -.56] }),
      aF: { ft: 'F', fo: [-.34, -.12], s: 'grip', b: 1, r: -70, z: 'front' }, aB: am(-.50, .34, 'open', 1, 40, 'back'), feet: { B: 'socks', F: 'battered_half' }, pair: 'B', fr: 3 }),   // heel tug
    SOx({ root: [-.42, -.95], ptilt: 8, lean: 34, bend: 10, tst: .93, head: { tilt: 22 }, lB: lg(-.32, 0, 0), lF: lg(-.27, -.28, -8, 1, { k: [-.13, -.54] }),
      aF: { ft: 'F', fo: [-.30, -.02], s: 'grip', b: 1, r: -80, z: 'front' }, aB: am(-.46, .38, 'open', 1, 40, 'back'), feet: { B: 'socks', F: 'battered' }, pair: 'B', ones: 2 }),   // heel in
    SOx({ root: [-.50, -.95], sq: [1.04, .96], lean: 10, bend: 2, head: { tilt: 22, dx: .03 }, lB: lg(-.32, 0, 0), lF: lg(-.58, 0, 2),
      aF: am(.10, .84, 'relax', -1, 10), aB: am(-.14, .88, 'relax', -1, 10, 'back'), feet: { B: 'socks', F: 'battered' }, pair: 'B', ones: 2 }),   // stomp (v2.1: pair 'B' again, as before the v2 fix: the shod near foot lands in front of the waiting shoe, whose heel shows behind it)
    SOx({ root: [-.66, -.955], lean: 4, head: { tilt: 26 }, lB: lg(-.809, -.03, 14), lF: lg(-.58, 0, 0),
      aF: am(.12, .86, 'relax', -1, 6), aB: am(-.20, .86, 'relax', -1, 6, 'back'), feet: { B: 'battered_half', F: 'battered' }, pair: '', fol: .5, fr: 2 }),   // the other toe in
    SOx({ root: [-.67, -.95], sq: [1.03, .97], lean: 6, head: { tilt: 24 }, lB: lg(-.78, -.015, -6), lF: lg(-.58, 0, 0),
      aF: am(.10, .88, 'relax', -1, 6), aB: am(-.16, .88, 'relax', -1, 6, 'back'), feet: { B: 'battered', F: 'battered' }, pair: '', ones: 2 }),   // ... wiggled in
    SOx({ root: [-.66, -.96], lean: 1, shrug: -.3, head: { tilt: 18, dx: .02 }, lB: lg(-.78, 0, -2), lF: lg(-.56, 0, 3),
      aF: am(.02, .95, 'relax', -1, 3), aB: am(-.06, .95, 'relax', -1, 3, 'back'), feet: { B: 'battered', F: 'battered' }, pair: '', fr: 3 }),
    X(SAM1, { root: [-.65, -.985], lB: lg(-.78, 0, -2), lF: lg(-.54, 0, 3), shrug: -.12, head: { tilt: 9, dx: .03 }, expr: 'meh',
      feet: { B: 'battered', F: 'battered' }, pair: '', fr: 8, settle: 1 })] };                                // resigned, eyes back on the box
  // the card gags, at SAM_PAIR_AFTER (pass it as opts.x / y): the pop-ups are camera left (local +x), about head height
  // inspect: leans in to the birthday party with his hands behind his back, squints, holds
  V2.inspect = { loop: false, follow: true, hero: 3, keys: [
    X(SAM1, { expr: 'notice', head: { tilt: 0, dx: .02 }, fr: 2 }),
    X(SAM1, X(BEHIND, { root: [-.01, -.982], lean: -3, expr: 'notice', head: { tilt: -2, dx: .0 }, fr: 2 })),                      // a little pull back
    X(SAM1, X(BEHIND, { root: [.04, -.978], lean: 12, bend: 6, tst: 1.02, expr: 'focus', head: { tilt: -6, dx: .06 }, lB: { a: 6 }, fr: 2 })),   // leans in
    X(SAM1, X(BEHIND, { root: [.06, -.976], lean: 16, bend: 9, tst: 1.03, expr: 'squint', head: { tilt: -10, dx: .09 }, lB: lg(-.13, -.01, 14), fr: 6, settle: 1 }))] };   // squints
  // brushoff ("Too casual."): straightens out of the inspect lean and dismisses it with one restrained hand, palm down,
  // a flick from the wrist toward camera left (1s), chin up. The far hand stays behind his back.
  V2.brushoff = { loop: false, follow: true, after: 'inspect', hero: 2, keys: [
    X(SAM1, { root: [.02, -.982], lean: 3, expr: 'bored', head: { tilt: -6, dx: .03 }, aF: am(.30, .66, 'palm', -1, 0), aB: BEHIND.aB, fr: 2 }),   // hand out, palm down
    X(SAM1, { root: [.01, -.985], lean: 0, expr: 'bored', shrug: .06, head: { tilt: -9, dx: .02 }, aF: am(.24, .64, 'palm', -1, 40), aB: BEHIND.aB, ones: 2 }),   // the wrist cocks
    X(SAM1, { root: [0, -.985], lean: -2, skew: -2, expr: 'bored', head: { tilt: -12, dx: .0 }, aF: am(.50, .58, 'palm', -1, -35, 'front', { splay: 1.25 }), aB: BEHIND.aB,
      smear: [{ limb: 'aF', from: [.26, .64], type: 'brush', n: 4 }], ones: 2 }),                                 // the flick: fingers out
    X(SAM1, { root: [0, -.985], lean: -2, expr: 'bored', head: { tilt: -12, dx: -.01 }, aF: am(.54, .60, 'relax', -1, -10, 'front', { splay: 1.1 }), aB: BEHIND.aB, ones: 2 }),   // wrist trails
    X(SAM1, { expr: 'smug', head: { tilt: -9, dx: .0 }, aF: am(.30, .80, 'relax', -1, 10), aB: BEHIND.aB, fr: 3 }),
    X(SAM1, { expr: 'smug', head: { tilt: -7, dx: .01 }, aB: BEHIND.aB, fr: 6, settle: 1 })] };                  // chin up
  // finger_push ("... somewhere nicer."): one fingertip slides the dinner table out of frame camera left. The hand
  // target in drawings 2-5 is the table's near edge at shoulder height (aF h [.80, .02]); move it with opts.mod.
  V2.finger_push = { loop: false, follow: true, hero: 4, keys: [
    X(SAM1, { expr: 'notice', head: { tilt: 6, dx: .03 }, fr: 2 }),
    X(SAM1, { root: [-.005, -.985], lean: -2, shrug: .1, expr: 'polite', head: { tilt: 0, dx: .02 }, aF: am(.30, .44, 'point', -1, -70), fr: 3 }),   // the finger goes up
    X(SAM1, { root: [.02, -.984], lean: 5, expr: 'polite', head: { tilt: 4, dx: .04 }, aF: am(.80, .02, 'point', -1, -6, 'front', { lead: .3, st: .04 }), fr: 2 }),   // on the edge
    X(SAM1, { root: [.03, -.983], lean: 8, bend: 3, expr: 'polite', head: { tilt: 4, dx: .05 }, aF: am(.86, .02, 'point', -1, -4, 'front', { lead: .4, st: .07 }), fr: 2 }),   // it starts to go
    X(SAM1, { root: [.05, -.985], lean: 12, bend: 6, skew: 2, expr: 'polite', head: { tilt: 3, dx: .06 }, lB: lg(-.13, -.01, 12), aF: am(.98, .0, 'point', -1, -2, 'front', { lead: .55, st: .12, fing: 1.1 }), ones: 2 }),   // push
    X(SAM1, { root: [.06, -.99], lean: 14, bend: 7, expr: 'polite', head: { tilt: 2, dx: .07 }, lB: lg(-.13, -.02, 20), aF: am(1.0, -.04, 'point', -1, 4, 'front', { lead: .6, st: .14, fing: 1.12 }), ones: 2 }),   // follow-through: past it
    X(SAM1, { root: [.02, -.985], lean: 4, expr: 'polite', head: { tilt: 2, dx: .04 }, aF: am(.44, .42, 'point', -1, -50), fr: 2 }),   // back
    X(SAM1, { expr: 'smug', head: { tilt: 0, dx: .03 }, aF: am(.02, .95, 'relax', -1, 4), fr: 6, settle: 1 })] };
  // recoil_v2 ("Absolutely not."): away from something huge camera left, on 1s, with unnecessary disgust: a freeze, the
  // snap back (smear), the extreme with a hand up to fend it off and the other clutching the vest, a shudder in three
  // drawings, then held disdain. From Look's RECOIL drawings; the hand stays up through the hold.
  const RC = (x2) => X(SAM1, X({ turn: .35, expr: 'disgust' }, x2));
  V2.recoil_v2 = { loop: false, follow: true, hero: 2, keys: [
    RC({ root: [0, -.975], tst: .97, shrug: .2, expr: 'notice', head: { tilt: -8, dx: .0 }, ones: 3 }),          // it looms: a freeze (3 frames: the 1s sum to 12, parity-safe)
    RC({ root: [-.05, -.968], skew: -14, tst: 1.1, lean: -12, bend: -8, shrug: .55, head: { tilt: -6, dx: -.05 }, expr: 'o',
      aF: am(.34, .30, 'palm', -1, -60, 'front', { splay: 1.6 }), aB: am(.20, .46, 'open', 1, 150, 'front', { splay: 1.4 }),
      smear: [{ limb: 'aF', from: [-.02, .95], via: [.20, .70], type: 'brush', n: 5 }], ones: 1 }),                                // the snap back
    RC({ root: [-.08, -.962], skew: -8, tst: 1.04, lean: -16, bend: -12, shrug: .6, head: { tilt: 4, dx: -.07 }, lB: lg(-.24, 0, -6), lF: lg(.11, -.01, -14),
      aF: am(.50, .32, 'palm', -1, -78, 'front', { splay: 1.4 }), aB: am(.30, .50, 'fist', 1, 160, 'front'), ones: 2 }),   // the extreme: away
    RC({ root: [-.075, -.962], skew: -5, lean: -14, bend: -10, shrug: .7, tst: .97, head: { tilt: 6, dx: -.065 }, lB: lg(-.24, 0, -6), lF: lg(.11, -.01, -14),
      aF: am(.52, .30, 'palm', -1, -82, 'front', { splay: 1.5 }), aB: am(.30, .48, 'fist', 1, 160, 'front'), ones: 2 }),   // shudder
    RC({ root: [-.08, -.962], skew: -7, lean: -15, bend: -11, shrug: .5, tst: 1.02, head: { tilt: 3, dx: -.07 }, lB: lg(-.24, 0, -6), lF: lg(.11, -.01, -14),
      aF: am(.49, .33, 'palm', -1, -76, 'front', { splay: 1.4 }), aB: am(.30, .50, 'fist', 1, 160, 'front'), ones: 2 }),
    RC({ root: [-.075, -.962], skew: -5, lean: -13, bend: -9, shrug: .6, head: { tilt: 5, dx: -.065 }, lB: lg(-.24, 0, -6), lF: lg(.11, -.01, -10),
      aF: am(.52, .31, 'palm', -1, -80, 'front', { splay: 1.4 }), aB: am(.30, .49, 'fist', 1, 160, 'front'), ones: 2 }),
    RC({ root: [-.06, -.965], skew: -2, lean: -9, bend: -5, shrug: .35, head: { tilt: 10, dx: -.04 }, lB: lg(-.24, 0, -4), lF: lg(.11, 0, -4),
      aF: am(.56, .30, 'palm', -1, -80, 'front', { splay: 1.2 }), aB: am(.26, .56, 'fist', 1, 150, 'front'), fr: 3 }),   // disdain
    RC({ root: [-.05, -.97], lean: -6, bend: -3, shrug: .28, expr: 'deadpan', head: { tilt: 12, dx: -.03 }, lB: lg(-.24, 0, -4), lF: lg(.11, 0, 0),
      aF: am(.58, .30, 'palm', -1, -80, 'front'), aB: am(-.06, .93, 'relax', -1, 4, 'back'), fr: 6, settle: 1 })] };   // the hand stays up
  // ---- Ep01 full production, §12: Present Sam (mark (620, 930), facing +1). The phone stays in his near hand (aF)
  // throughout: a dark slab with a cool glint (PGL; no lilac on Present Sam), info.propF = the screen centre.
  const PGL = '#cdd5de';
  const PHN = (x, y, r, x2) => am(x, y, 'phone', -1, r, 'front', Object.assign({ tt: 0, glint: PGL }, x2 || {}));
  const PS = (x2) => X(SAM1, X({ turn: .32, expr: 'blank', head: { tilt: 22, dx: .05 }, aF: PHN(.36, .34, -34), aB: am(-.06, .94, 'relax', -1, 3, 'back') }, x2));
  // phone_v2: scrolling; the buzz (a startle on 1s: the phone jerks up, shoulders up, eyes wide), an overshoot, reads it
  V2.phone_v2 = { loop: false, follow: true, hero: 2, keys: [
    PS({ lean: 3, fr: 4 }),                                                                                             // scrolling
    PS({ lean: 3, head: { tilt: 24 }, aF: PHN(.36, .33, -36, { tt: .8 }), fr: 3 }),                                   // the thumb flicks
    PS({ root: [-.01, -.995], tst: 1.05, shrug: .36, lean: -4, skew: -3, head: { tilt: 6, dx: .02 }, expr: 'notice',
      aF: PHN(.42, .20, -52), aB: am(-.12, .84, 'open', 1, 20, 'back', { splay: 1.3 }), ones: 2 }),                  // BZZT
    PS({ root: [-.012, -.998], tst: 1.07, shrug: .44, lean: -6, skew: -4, head: { tilt: 2, dx: .01 }, expr: 'o',
      aF: PHN(.44, .15, -58), aB: am(-.14, .80, 'open', 1, 26, 'back', { splay: 1.4 }), ones: 2 }),                  // overshoot
    PS({ root: [0, -.988], tst: 1.01, shrug: .18, head: { tilt: 16, dx: .04 }, expr: 'notice', aF: PHN(.38, .28, -42), fol: .3, fr: 2 }),   // settles (v2 fix: fol .3, the sleeve no longer lags off the elbow)
    PS({ shrug: .1, head: { tilt: 22, dx: .05 }, expr: 'meh', aF: PHN(.36, .33, -36, { tt: .3 }), fr: 8, settle: 1 })] };   // reads it
  // wedged_v2: four hits, each an impact on 1s (2 frames), a settle on 2s and a hold; they pile up (H1 laundry on his
  // back: shoved forward, squashed; H2 groceries on his front: squeezed narrow and tall, elbows pinned, the phone up;
  // H3 envelopes on his head and back shoulder: ducks, the neck sinks, one eye screwed shut; H4 his back hand to his
  // stomach: a hollow sag), then the wedged hold (12-13: a breath, the eyes dart; loop it). info.extents = the
  // silhouette's x at hip and shoulder height (props left out), for the chores pressing on him.
  const WG = (x2) => PS(X({ expr: 'strain', head: { tilt: 14, dx: .03 } }, x2));
  const PIN = am(.0, .70, 'fist', 1, 10, 'back');                                                                       // the far elbow pinned to his side
  const WH4 = { root: [-.006, -.968], tst: 1.03, sq: [.97, 1], bend: -6, lean: 1, shrug: .38, head: { tilt: 16, dx: .03, nl: .62 },
    aF: PHN(.52, .34, -40), aB: am(.20, .50, 'relax', 1, -84, 'front') };   // v2 fix: the phone held out, clear of his chest (was PHN(.26, .12, -70), aB h [.25, .47])
  V2.wedged_v2 = { loop: false, follow: true, extents: true, hero: 12, keys: [
    WG({ root: [.05, -.962], lean: 11, bend: 7, tst: .92, sq: [1.04, .96], shrug: .22, skew: 5, head: { tilt: 12, dx: .07 }, expr: 'o',
      lB: lg(-.20, -.015, 12), lF: lg(.16, 0, -4), aF: PHN(.42, .38, -26), aB: am(-.22, .82, 'open', 1, 24, 'back', { splay: 1.3 }), ones: 2 }),   // H1: laundry
    WG({ root: [.04, -.968], lean: 8, bend: 5, tst: .95, sq: [1.02, .98], shrug: .17, skew: 2, head: { tilt: 16, dx: .07 }, expr: 'notice',
      lB: lg(-.17, -.01, 8), lF: lg(.14, 0, 0), aF: PHN(.38, .38, -30), aB: am(-.18, .86, 'relax', 1, 14, 'back'), fr: 2 }),
    WG({ root: [.03, -.972], lean: 7, bend: 4, tst: .97, shrug: .15, head: { tilt: 18, dx: .07 }, expr: 'meh',
      lB: lg(-.16, 0, 4), lF: lg(.13, 0, 0), aF: PHN(.37, .37, -32), aB: am(-.12, .90, 'relax', -1, 6, 'back'), fr: 6, settle: 1 }),
    WG({ root: [-.02, -.992], lean: -6, bend: -2, tst: 1.13, sq: [.95, 1], shrug: .34, skew: -4, head: { tilt: -4, dx: -.02 }, expr: 'notice',
      lB: lg(-.10, 0, 0), lF: lg(.08, 0, 0), aF: PHN(.26, .06, -76), aB: PIN, ones: 2 }),                            // H2: groceries
    WG({ root: [-.01, -.99], lean: -3, tst: 1.09, sq: [.96, 1], shrug: .30, head: { tilt: 2, dx: 0 }, lB: lg(-.10, 0, 0), lF: lg(.08, 0, 0),
      aF: PHN(.26, .08, -74), aB: PIN, fr: 2 }),
    WG({ root: [-.01, -.99], lean: -2, tst: 1.10, sq: [.96, 1], shrug: .30, head: { tilt: 4, dx: .01 }, lB: lg(-.10, 0, 0), lF: lg(.08, 0, 0),
      aF: PHN(.26, .09, -73), aB: PIN, fr: 6, settle: 1 }),
    WG({ root: [0, -.975], lean: 4, bend: 2, skew: 4, tst: 1.0, sq: [.97, 1], shrug: .56, head: { tilt: 20, dx: .03, nl: .3 }, expr: 'wince',
      lB: lg(-.10, 0, 0), lF: lg(.08, 0, 0), aF: PHN(.26, .11, -71), aB: PIN, ones: 2 }),                            // H3: envelopes
    WG({ root: [0, -.98], lean: 2, skew: 2, tst: 1.04, sq: [.97, 1], shrug: .5, head: { tilt: 15, dx: .03, nl: .42 }, expr: 'wince',
      lB: lg(-.10, 0, 0), lF: lg(.08, 0, 0), aF: PHN(.26, .11, -71), aB: PIN, fr: 2 }),
    WG({ root: [0, -.982], lean: 1, tst: 1.05, sq: [.97, 1], shrug: .48, head: { tilt: 13, dx: .03, nl: .48 },
      lB: lg(-.10, 0, 0), lF: lg(.08, 0, 0), aF: PHN(.26, .11, -71), aB: PIN, fr: 6, settle: 1 }),
    WG(X(WH4, { root: [-.012, -.962], bend: -8, tst: .98, shrug: .42, head: { tilt: 20 }, expr: 'o', lB: lg(-.11, 0, -2), lF: lg(.08, 0, 2),
      aB: am(.22, .48, 'open', 1, -76, 'front', { splay: 1.15 }), ones: 2 })),                                           // H4: the stomach (v2 fix: was h [.27, .45])
    WG(X(WH4, { root: [-.008, -.966], bend: -7, tst: 1.01, head: { tilt: 18 }, expr: 'guilty', lB: lg(-.11, 0, -2), lF: lg(.08, 0, 2), fr: 2 })),
    WG(X(WH4, { lB: lg(-.11, 0, -2), lF: lg(.08, 0, 2), expr: 'guilty', fr: 6, settle: 1 })),
    WG(X(WH4, { root: [-.006, -.966], tst: 1.04, lB: lg(-.11, 0, -2), lF: lg(.08, 0, 2), expr: 'strain', fr: 4 })),       // wedged: breath in, eyes forward
    WG(X(WH4, { root: [-.006, -.969], tst: 1.025, shrug: .40, lB: lg(-.11, 0, -2), lF: lg(.08, 0, 2), expr: 'strainb', head: { tilt: 17 }, fr: 4 }))] };   // out, eyes back
  // generous_v2: chin up, eyes closed, the phone hand opens palm up with the phone lying on it; eased on 2s, then held
  const GEN = (x2) => PS(X({ holdF: 'phone', expr: 'serene' }, x2));
  V2.generous_v2 = { loop: false, follow: true, hero: 3, keys: [
    PS({ root: [0, -.978], tst: .99, shrug: .24, head: { tilt: 12, dx: .03 }, expr: 'calm', aF: PHN(.34, .30, -40), fr: 3 }),   // a small gather
    GEN({ root: [0, -.986], tst: 1.02, shrug: .08, lean: -2, head: { tilt: -4, dx: .02 }, aF: am(.46, .50, 'palm', -1, -4, 'front', { hs: 'palm', flip: false, glint: PGL }), fr: 3 }),
    GEN({ root: [-.005, -.99], tst: 1.04, lean: -4, bend: -3, head: { tilt: -16, dx: .01 }, aF: am(.60, .48, 'palm', -1, -10, 'front', { hs: 'palm', flip: false, glint: PGL }), fr: 3 }),
    GEN({ root: [-.005, -.99], tst: 1.035, lean: -4, bend: -3, head: { tilt: -14, dx: .01 }, aF: am(.61, .49, 'palm', -1, -10, 'front', { hs: 'palm', flip: false, glint: PGL }), fr: 9, settle: 1 })] };   // held
  // ---- the guard
  const HATU = (r, up) => Object.assign(HAT(r), { up: up == null ? .4 : up });
  V2.hat_fix_v2 = { loop: false, follow: true, hero: 6, keys: [
    X(GD, { hatTilt: 9, expr: 'deadpan', fr: 4 }),                                                                 // crooked
    X(GD, { hatTilt: 9, expr: 'fussy', head: { tilt: -10 }, aF: HATU(-10, .45), ones: 2 }),                       // snaps up
    X(GD, { hatTilt: -5, expr: 'fussy', head: { tilt: -3 }, tst: 1.03, aF: HATU(-2, .5), ones: 2 }),               // tug 1, past straight
    X(GD, { hatTilt: 3, expr: 'fussy', head: { tilt: -12 }, aF: HATU(4, .38), fr: 2 }),                            // it rocks back
    X(GD, { hatTilt: -2, expr: 'fussy', head: { tilt: -5 }, tst: 1.02, aF: HATU(0, .48), ones: 2 }),                // tug 2
    X(GD, { hatTilt: 0, expr: 'proud', head: { tilt: -17 }, aF: am(-.04, .70, 'fist', 1, 10, 'back'), fr: 2 }),   // lets go: the kepi lags
    X(GD, { hatTilt: 0, expr: 'proud', bend: -3, head: { tilt: -15 }, fr: 8, settle: 1 })] };
  // Ep01 §19 (P7, act 5, Look B): hat_fix_v3 = hat_fix_v2 from the kepi at 5 deg (E8 / F2's guard_stand hatTilt 5:
  // drawing 0 is that, so the cut-in has no pop), smaller tugs, a shorter settle; look_vacancy_v2 follows it: the
  // caretaker looks at the empty pedestal, the proud chest goes out of him, and he holds, still.
  V2.hat_fix_v3 = { loop: false, follow: true, hero: 5, keys: [
    X(GD, { hatTilt: 5, fr: 2 }),                                                                                  // = guard_stand 0 at hatTilt 5
    X(GD, { hatTilt: 5, expr: 'fussy', head: { tilt: -10 }, aF: HATU(-10, .45), ones: 2 }),                       // the hand snaps up
    X(GD, { hatTilt: -3, expr: 'fussy', head: { tilt: -4 }, tst: 1.02, aF: HATU(-3, .5), ones: 2 }),               // tug 1, a touch past straight
    X(GD, { hatTilt: 1.5, expr: 'fussy', head: { tilt: -12 }, aF: HATU(3, .4), fr: 2 }),                           // it rocks back
    X(GD, { hatTilt: -1, expr: 'fussy', head: { tilt: -6 }, tst: 1.01, aF: HATU(0, .48), ones: 2 }),                // tug 2
    X(GD, { hatTilt: 0, expr: 'proud', head: { tilt: -16 }, aF: am(-.04, .70, 'fist', 1, 10, 'back'), fr: 2 }),    // lets go
    X(GD, { hatTilt: 0, expr: 'proud', bend: -3, head: { tilt: -15 }, fr: 4, settle: 1 })] };                      // straight
  const LV = (x2) => X(GD, X({ hatTilt: 0 }, x2));
  V2.look_vacancy_v2 = { loop: false, follow: true, after: 'hat_fix_v3', hero: 3, keys: [
    LV({ bend: -3, head: { tilt: -9 }, expr: 'deadpan', fr: 2 }),                                                   // his eyes go to the empty cushion
    LV({ root: [0, -.958], lean: -5, arch: .03, bend: -1, head: { tilt: -7 }, expr: 'wistful', fr: 3 }),            // it sinks in
    LV({ root: [0, -.951], lean: 3, arch: -.02, bend: 2, ptilt: -2, shrug: -.10, head: { tilt: -2, dx: .03 }, expr: 'wistful', fr: 3 }),   // the chest goes out of him
    LV({ root: [0, -.953], lean: 2, arch: -.02, bend: 2, ptilt: -2, shrug: -.09, head: { tilt: -4, dx: .03 }, expr: 'wistful', fr: 12, settle: 1 })] };   // held, still
  // finger_rule_v2 (E8, "please do not touch"): the near hand comes round from behind his back and the forefinger goes
  // up beside his head, eased in (slow into the landing, drawing 3), held, eased back down to his stand.
  const FRP = (x, y, r, s) => am(x, y, s || 'point', -1, r, 'front');
  V2.finger_rule_v2 = { loop: false, follow: true, hero: 3, keys: [
    X(GD, { fr: 2 }),                                                                                              // = guard_stand 0
    X(GD, { head: { tilt: -15 }, aF: FRP(.06, .50, -20, 'relax'), fr: 1 }),                                       // the hand comes round
    X(GD, { head: { tilt: -14 }, tst: 1.01, aF: FRP(.50, -.08, -10), fr: 1 }),                                     // up (most of the way)
    X(GD, { head: { tilt: -16 }, tst: 1.02, expr: 'deadpan', aF: FRP(.62, -.40, 4), fr: 1 }),                   // THE RULE: the finger up
    X(GD, { head: { tilt: -15 }, tst: 1.015, expr: 'deadpan', aF: FRP(.61, -.37, 2), fr: 16, settle: 1 }),     // held
    X(GD, { head: { tilt: -15 }, tst: 1.01, aF: FRP(.56, -.20, -6), fr: 1 }),                                     // it eases down
    X(GD, { head: { tilt: -15 }, aF: FRP(.30, .30, -40, 'relax'), fr: 1 }),
    X(GD, { aF: am(-.08, .66, 'fist', 1, 4, 'back'), fr: 1 }),                                                      // behind his back again
    X(GD, { fr: 4, settle: 1 })] };                                                                                // = guard_stand 0
  // Ep01 §19 item 7 (P6, act 5 F1, Look B): the street. stroll_v2, an easy Tuesday walk in the new shoes, in place (the
  // pavement scrolls under him at POPP.stride): 12 drawings on 2s, 6 a step, stride .11 leg a drawing. Every foot on the
  // ground is planted: the heel strikes (toe up), the foot rolls flat, the heel peels up and it leaves off the toe, and
  // the sole point that touches travels exactly -stride a drawing. The sole points are Sam's (leg 318, ankle 24, hero
  // shoe), so it is a Sam pose. Drawing 0: leg F's heel strike (leg F is the far leg facing +1, his left).
  const SVS = .11, SVA = .34, SVL = 318, SVH = [-34.5, 24], SVT = [92, 21];   // stride; leg F's flat ankle x on drawing 0; the sole's heel corner and toe (ankle px: its lowest points tipped back, tipped forward)
  const SVP = (C, a, X) => { const r = a * D2R, c = Math.cos(r), s = Math.sin(r); return [X - (C[0] * c - C[1] * s) / SVL, (24 - (C[0] * s + C[1] * c)) / SVL]; };   // the ankle that puts sole point C on the ground at x X
  const SVG = (C, i) => SVA + C[0] / SVL - i * SVS;                                                                     // C's ground x on stance drawing i
  const SVC = (C, a, i) => lg(...SVP(C, a, SVG(C, i)), a);
  const SVF = [SVC(SVH, -16, 0), SVC(SVH, -5, 1), lg(SVA - 2 * SVS, 0, 0), lg(SVA - 3 * SVS, 0, 0), lg(SVA - 4 * SVS, 0, 0),   // heel strike, down, flat (3 passing, 4 up)
    SVC(SVT, 10, 5), SVC(SVT, 24, 6), SVC(SVT, 36, 7),                                                                // the heel peels up, on the toe, off it
    lg(-.24, -.20, 40), lg(.01, -.13, 16), lg(.24, -.075, -6), lg(.34, -.045, -20)];                                 // the swing (9 passing: the toe skims low)
  const SVR = [-.955, -.93, -.94, -.958, -.975, -.962], SVPT = [4, 3, 0, -2, -4, -1], SVHT = [-2, 1, 0, -2, -3, -2];   // per step: root y, pelvis tilt, head
  const SVW = i => Math.cos(2 * Math.PI * (i - 1) / 12);                                                               // the arm swing, a drawing behind the legs
  const SVK = i => { const j = i % 6, w = SVW(i);
    return { turn: .8, lean: 3, tilt: -2, root: [0, SVR[j]], ptilt: SVPT[j], head: { tilt: SVHT[j] }, expr: 'calm', lF: SVF[i], lB: SVF[(i + 6) % 12],
      aB: am(.04 + .20 * w, .91 - .05 * Math.max(0, w), 'relax', -1, -8 * w, 'front'), aF: am(.04 - .20 * w, .91 - .05 * Math.max(0, -w), 'relax', -1, 8 * w, 'back'), fr: 1 }; };
  V2.stroll_v2 = { loop: true, follow: true, stride: SVS, keys: [...Array(12).keys()].map(SVK) };
  // toe_catch_v2: stroll_v2 with the first scuff in it, 25 drawings on 2s at the same stride (loop false). 0-9 =
  // stroll_v2 0-9. 10 THE CATCH: leg F (the far leg, the scuffed shoe) swings through low and its toe stubs the lip
  // (info.toeF 8 px up at scale 1). 11 the hitch: the toe held at the lip (it travels with the pavement), the heel kicks
  // up, the knee goes on, he pitches forward, the hands flick open. 12 the foot comes free, up over the lip. 13 it lands
  // a drawing late (a flatter heel strike) while the other foot rolls off its toe. 14 that foot leaves. 15-24 =
  // stroll_v2 2-11 (the catch costs one drawing), then stroll_v2 0 again. Every planted foot stays planted.
  const TCK = (i, x2) => X(SVK(i), x2);
  V2.toe_catch_v2 = { loop: false, follow: true, after: 'stroll_v2', stride: SVS, hero: 11, keys: [...Array(10).keys()].map(i => SVK(i)).concat([
    TCK(10, { lF: lg(.167, -.045, 8), lean: 5, root: [0, -.962], aB: { s: 'open' }, aF: { s: 'open' } }),                                                     // 10 the catch
    TCK(11, { lF: lg(.14, -.17, 38), lean: 12, bend: 4, root: [0, -.93], shrug: .12, head: { tilt: 6 }, expr: 'o',
      aB: am(.30, .75, 'open', -1, -30, 'front', { splay: 1.3 }), aF: am(-.30, .78, 'open', -1, 20, 'back', { splay: 1.3 }) }),                                   // 11 the hitch
    TCK(0, { lF: lg(.20, -.18, 8), lean: 9, bend: 2, root: [0, -.945], shrug: .06, head: { tilt: 3 }, expr: 'notice',
      aB: am(.24, .80, 'open', -1, -16, 'front'), aF: am(-.20, .84, 'relax', -1, 12, 'back') }),                                                                 // 12 free, over the lip
    TCK(1, { lF: SVC(SVH, -10, 0), lean: 6, root: [0, -.925], expr: 'notice' }),                                                                               // 13 lands
    TCK(1, { lB: lg(-.29, -.19, 40), lean: 4 })],                                                                                                              // 14 the other foot leaves
    [...Array(10).keys()].map(i => SVK(i + 2))) };
  V2.heel_clicks_v2 = { loop: false, follow: true, hero: 2, keys: [
    X(GD, { expr: 'deadpan', fr: 2 }),
    X(GD, { root: [0, -.92], tst: .93, expr: 'proud', ones: 2 }),                                                  // dip
    X(GD, { root: [0, -.98], air: .07, tst: 1.05, head: { tilt: -18 }, lB: lg(0, -.08, -22, 1), lF: lg(.02, -.08, 22, 1), expr: 'proud', ones: 2 }),   // click
    X(GD, { root: [0, -.93], tst: .94, sq: [1.04, .96], expr: 'proud', ones: 2 }),                                 // land
    X(GD, { root: [0, -.93], tst: .95, expr: 'proud', ones: 2 }),
    X(GD, { root: [0, -.98], air: .06, tst: 1.04, head: { tilt: -18 }, lB: lg(0, -.07, -20, 1), lF: lg(.02, -.07, 20, 1), expr: 'proud', ones: 2 }),
    X(GD, { root: [0, -.93], tst: .95, sq: [1.03, .97], expr: 'proud', ones: 2 }),
    X(GD, { expr: 'proud', head: { tilt: -18 }, fr: 8, settle: 1 })] };
  // the velvet rope: the hook goes onto the right post at his shoulder height, a fussy reach that ends on tiptoe (the
  // scene draws rope and post at info.handF); anticipation, the reach, a stretch on tiptoe, a strain, the click, back
  // on his heels, proud. Rev 2: from the wardrobe mark (1256, 956), facing -1, scale EP01.SAM_SCALE, the strain
  // drawing's handF lands on the right post's hook (1114, 804); the stretch is about 16 px short of it.
  V2.rope_v2 = { loop: false, follow: true, hero: 3, keys: [
    X(GD, { expr: 'fussy', head: { tilt: -10 }, aF: am(.30, .40, 'grip', -1, -40, 'back'), fr: 4 }),
    X(GD, { root: [-.02, -.93], tst: .94, lean: -12, head: { tilt: -6 }, expr: 'fussy', aF: am(.10, .46, 'grip', -1, -30, 'back'), fr: 2 }),
    X(GD, { root: [.0, -.97], lean: 4, bend: 2, tst: 1.04, head: { tilt: -18 }, expr: 'fussy', lB: lg(-.10, -.02, 16),
      aF: am(.52, .26, 'grip', -1, -40, 'back', { lead: .3, up: .15, st: .06 }), ones: 2 }),
    X(GD, { root: [-.005, -.995], lean: 6, bend: 3, tst: 1.1, head: { tilt: -22 }, expr: 'fussy', lB: lg(-.14, -.07, 36), lF: lg(.08, -.04, 34),
      aF: am(.66, .33, 'grip', -1, -50, 'back', { lead: .4, up: .18, st: .1 }), fr: 3 }),                      // the stretch, on tiptoe
    X(GD, { root: [0, -1.0], lean: 8, bend: 4, tst: 1.12, head: { tilt: -24 }, expr: 'fussy', lB: lg(-.15, -.08, 40), lF: lg(.08, -.05, 40),
      aF: am(.745, .30, 'grip', -1, -52, 'back', { lead: .45, up: .2, st: .12 }), fr: 2 }),                     // strain: on the hook
    X(GD, { root: [.0, -.95], lean: 2, tst: .95, head: { tilt: -16 }, expr: 'proud', lB: lg(-.08, 0, -4), lF: lg(.10, 0, 6),
      aF: am(.50, .36, 'open', -1, -50, 'back', { lead: .15 }), ones: 2 }),                                      // click: back on his heels
    X(GD, { root: [-.03, -.96], lean: -10, head: { tilt: -20 }, expr: 'proud', fr: 3 }),
    X(GD, { root: [-.03, -.96], lean: -9, bend: -4, head: { tilt: -21 }, expr: 'proud', fr: 8, settle: 1 })] };
  // "promoted": a proud heel click, bigger: dip, launch with the chest out, the click at the top, land, overshoot, hold
  V2.promoted_v2 = { loop: false, follow: true, hero: 3, keys: [
    X(GD, { expr: 'deadpan', fr: 2 }),
    X(GD, { root: [0, -.90], tst: .9, bend: 4, head: { tilt: -6 }, expr: 'proud', ones: 2 }),
    X(GD, { root: [0, -.99], air: .10, tst: 1.12, bend: -6, head: { tilt: -15 }, lB: lg(0, -.10, -26, 1), lF: lg(.02, -.10, 26, 1), expr: 'proud', ones: 2 }),
    X(GD, { root: [0, -.99], air: .16, tst: 1.08, bend: -6, head: { tilt: -14 }, lB: lg(.01, -.16, -32, 1), lF: lg(.02, -.16, 32, 1), expr: 'proud', ones: 2 }),
    X(GD, { root: [0, -.92], sq: [1.08, .92], tst: .92, bend: -2, head: { tilt: -12 }, expr: 'proud', ones: 2 }),
    X(GD, { tst: 1.05, bend: -6, head: { tilt: -20 }, expr: 'proud', fr: 1 }),
    X(GD, { bend: -5, head: { tilt: -19 }, expr: 'proud', fr: 10, settle: 1 })] };
  // rev 2: the salute to the box on the proud click ("pro-MO-ted"). salute_v2 starts on promoted_v2's click drawing
  // (drawing 3: the apex) and replaces the rest of it: the near hand snaps to the brim in one drawing (brush smear),
  // lands with it there, the chest rebounds, held. promoted_v3 = promoted_v2 drawings 0-2 + salute_v2.
  const SAL = (x2) => X(GD, X({ expr: 'proud', aF: { at: 'hat', s: 'salute', b: -1, r: -60, z: 'front', ao: [.6, .45] } }, x2));   // elbow forward, the blade to the brim
  V2.salute_v2 = { loop: false, follow: true, after: 'promoted_v2', hero: 3, keys: [
    SAL({ root: [0, -.99], air: .16, tst: 1.08, bend: -6, head: { tilt: -14 }, lB: lg(.01, -.16, -32, 1), lF: lg(.02, -.16, 32, 1),
      smear: [{ limb: 'aF', from: [-.18, .72], via: [.30, .40], type: 'brush', n: 4 }], ones: 2 }),             // click + the snap up
    SAL({ root: [0, -.92], sq: [1.08, .92], tst: .92, bend: -2, head: { tilt: -12 }, ones: 2 }),                // lands, the hand stays
    SAL({ tst: 1.05, bend: -6, head: { tilt: -20 }, ones: 2 }),                                                 // the chest comes up
    SAL({ bend: -5, head: { tilt: -19 }, fr: 10, settle: 1 })] };                                               // held
  V2.promoted_v3 = { loop: false, follow: true, hero: 3, keys: V2.promoted_v2.keys.slice(0, 3).concat(V2.salute_v2.keys) };
  // ---- Ep01 full production, §7: the guard against the builders. usher_v2 (loop) then usher_wobble_v2; stamp_v2 aims
  // with opts.aimF (the stamp's face lands on it in the slam and press drawings).
  const UG = (x2) => X(GD, X({ lean: 2, head: { tilt: -8 }, expr: 'fussy' }, x2));
  const PALM = (x, y, r, z, x2) => am(x, y, 'palm', -1, r, z || 'back', x2);
  V2.usher_v2 = { loop: true, follow: true, stride: .06, keys: [
    UG({ root: [0, -.958], lB: lg(-.06, 0, -6), lF: lg(.06, 0, 4), aF: PALM(.52, .28, -84, 'back', { splay: 1.2 }), aB: PALM(.42, .52, -80), fr: 2 }),   // palms out
    UG({ root: [.02, -.95], lean: 8, bend: 3, head: { tilt: -4 }, lB: lg(0, -.05, 18), lF: lg(0, 0, 0), aF: PALM(.80, .14, -88, 'back', { splay: 1.4 }), aB: PALM(.70, .42, -86, 'back', { splay: 1.3 }), ones: 2 }),   // shoo (1s), the back foot steps
    UG({ root: [0, -.958], lB: lg(.06, 0, 4), lF: lg(-.06, 0, -6), aF: PALM(.50, .30, -84, 'back', { splay: 1.2 }), aB: PALM(.40, .54, -80), fr: 2 }),
    UG({ root: [.02, -.95], lean: 8, bend: 3, head: { tilt: -4 }, lB: lg(0, 0, 0), lF: lg(0, -.05, 18), aF: PALM(.80, .14, -88, 'back', { splay: 1.4 }), aB: PALM(.70, .42, -86, 'back', { splay: 1.3 }), ones: 2 })] };   // shoo, the front foot steps
  V2.usher_wobble_v2 = { loop: false, follow: true, after: 'usher_v2', hero: 3, keys: [
    UG({ hatTilt: 7, root: [0, -.955], lB: lg(-.06, 0, -6), lF: lg(.06, 0, 4), aF: PALM(.44, .40, -70), aB: PALM(.32, .46, -70), ones: 2 }),   // stops: the kepi tips on
    UG({ hatTilt: -5, root: [0, -.96], lB: lg(-.06, 0, -8), lF: lg(.07, 0, 8), head: { tilt: -12 }, expr: 'deadpan', aF: am(-.06, .72, 'fist', 1, 10, 'back'), aB: am(-.16, .70, 'fist', 1, 0, 'back'), ones: 2 }),
    X(GD, { hatTilt: 3, head: { tilt: -14 }, fr: 2 }),
    X(GD, { hatTilt: 0, head: { tilt: -16 }, expr: 'proud', fr: 6, settle: 1 })] };                                     // settled
  const STP = (x2) => X(GD, X({ holdF: 'stamp', expr: 'fussy' }, x2));
  V2.stamp_v2 = { loop: false, follow: true, hero: 3, keys: [
    STP({ head: { tilt: -6 }, aF: am(.34, .46, 'grip', -1, 40, 'back'), fr: 3 }),                                       // eyes the card
    STP({ root: [-.01, -.985], lean: -14, bend: -5, tst: 1.05, head: { tilt: -18 }, aF: am(.46, -.86, 'grip', -1, 150, 'back'), fr: 3 }),   // raised, clear of the face
    STP({ lean: 6, bend: 2, head: { tilt: -10, dx: -.04 }, expr: 'deadpan', aF: { at: 'aim', ap: [88, -129], ao: [-.25, -1.7], s: 'grip', b: -1, ra: 80, z: 'back' },
      smear: [{ limb: 'aF', from: [.46, -.86], via: [.86, -.36], type: 'brush', n: 5, col: 'sleeve' }], ones: 1 }),                  // the smear
    STP({ root: [0, -.93], lean: 12, bend: 2, sq: [1.05, .95], head: { tilt: -8, dx: -.05 }, expr: 'deadpan', aF: { at: 'aim', ap: [88, -129], ao: [0, -1.27], s: 'grip', b: -1, ra: 90, z: 'back' }, ones: 1 }),   // SLAM (1s)
    STP({ root: [0, -.945], lean: 10, bend: 1, head: { tilt: -8, dx: -.05 }, expr: 'deadpan', aF: { at: 'aim', ap: [88, -129], ao: [0, -1.27], s: 'grip', b: -1, ra: 90, z: 'back' }, fr: 3 }),   // pressed
    STP({ lean: 2, head: { tilt: -16, dx: -.03 }, expr: 'proud', aF: { at: 'aim', ap: [88, -129], ao: [-.12, -1.95], s: 'grip', b: -1, ra: 84, z: 'back' }, fr: 2 }),   // lift
    STP({ lean: -6, head: { tilt: -18 }, expr: 'proud', aF: am(.40, .40, 'grip', -1, 40, 'back'), fr: 8, settle: 1 })] };   // proud
  // ---- Ep01 full production, §7: the workers (CAST.worker_a / worker_b; any facing). WS: their stand.
  const WS = { turn: .5, root: [0, -.965], lean: 2, ptilt: 3, tilt: -2, head: { tilt: 4, dx: .02 }, expr: 'neutral',
    lB: lg(-.16, 0, -3), lF: lg(.14, 0, 4), aF: am(.04, .94, 'relax', -1, 4), aB: am(-.06, .94, 'relax', -1, 3, 'back') };
  // walk keys with shorter steps (sx: feet and knees in x, sy: lift, ax: arm swing), the root raised to match
  const STEP = (k, sx, sy, ax) => {
    const q = Object.assign({}, k, { root: [k.root[0] * sx, -.975 + (k.root[1] + .975) * sx] });
    for (const l of ['lB', 'lF']) { q[l] = Object.assign({}, k[l], { f: [k[l].f[0] * sx, k[l].f[1] * sy], a: (k[l].a || 0) * sy }); if (k[l].k) q[l].k = [k[l].k[0] * sx, k[l].k[1]]; }
    for (const a of ['aB', 'aF']) if (k[a] && k[a].h) q[a] = Object.assign({}, k[a], { h: [k[a].h[0] * ax, k[a].h[1]] });
    return q;
  };
  V2.work_stand_v2 = { loop: true, keys: [X(WS, { fr: 12 }), X(WS, { root: [0, -.968], head: { tilt: 2, dx: .02 }, fr: 12 })] };
  // carry_v2: a walk on 2s under a column drum on the FAR shoulder: info.carry = the drum's origin (World's columnCarry
  // contact), carryScale its s, carryFlip true when facing -1 (draw it mirrored); draw the drum BEFORE the figure.
  V2.carry_v2 = { loop: true, follow: true, stride: .15, keys: POSES.walk.keys.map(k => X(STEP(k, .75, .7, .7), { turn: .5, lean: 4, shrug: .12, carry: 1,
    head: { tilt: 6, dx: .02 }, expr: 'focus', aF: { s: 'relax', z: 'front' }, aB: { at: 'carry', s: 'grip', b: 1, r: 0, z: 'back' } })) };
  // drill_v2: kneels at the drill (World's POPW.drill / museumWing drill; aimF = its grip), a 6-drawing rattle on 1s
  // (1 s at 12 fps: pass drillT = t - .25 s so the drill rattles with him), then a hold
  const KN = { turn: .5, root: [-.08, -.38], lean: 36, bend: 10, head: { tilt: 6, dx: .08 }, expr: 'focus',
    lB: lg(-.40, -.12, 60, 1, { k: [-.10, 0] }), lF: lg(.20, 0, 0, 1, { k: [.30, -.40] }),
    aF: { at: 'aim', ap: [217, -9], ao: [-.1, -.3], s: 'grip', b: -1, r: 10, z: 'front' }, aB: { at: 'aim', ap: [236, -83], ao: [-.2, -.4], s: 'grip', b: -1, r: 30, z: 'back' } };
  const RJ = [[1, -1, 3], [-1, 0, -2], [1, -1, 2], [-1, 0, -3], [1, -1, 2], [-1, 0, -1]];   // the rattle: x, y, head (deg)
  V2.drill_v2 = { loop: false, follow: true, hero: 1, keys: [X(KN, { fr: 3 })].concat(RJ.map(([jx, jy, jh], i) => X(KN, {
    root: [-.08 + jx * .006, -.38 + jy * .006], shrug: i % 2 ? .18 : .28, head: { tilt: 6 + jh }, expr: 'strain', aF: { ao: [-.1 + jx * .04, -.3 + jy * .04] }, aB: { ao: [-.2 + jx * .03, -.4 + jy * .03] }, ones: 1 })),
    [X(KN, { expr: 'neutral', head: { tilt: 4 }, fr: 6, settle: 1 })]) };
  // hammer_v2: a loop of blows on the scaffold, one every .5 s; info.propF = the hammer's striking face (aimF: where the
  // impact drawing lands it)
  const HM = (x2) => X(WS, X({ turn: .8, holdF: 'hammer', expr: 'focus', lB: lg(-.20, 0, -4), lF: lg(.20, 0, 4), aB: am(.06, .90, 'relax', -1, 4, 'back') }, x2));
  V2.hammer_v2 = { loop: true, follow: true, hero: 2, keys: [
    HM({ lean: -6, bend: -5, head: { tilt: -4 }, aF: am(-.50, -.30, 'grip', 1, -20, 'front'), fr: 3 }),                // cocked back
    HM({ lean: 4, bend: 2, aF: am(.40, -.56, 'grip', -1, -110, 'front'), smear: [{ limb: 'aF', from: [-.50, -.30], via: [-.10, -.86], type: 'brush', n: 5 }], ones: 1 }),
    HM({ lean: 9, bend: 4, root: [.01, -.955], sq: [1.03, .97], expr: 'strain', aF: { at: 'aim', ap: [280, -500], ao: [-.48, 1.64], s: 'grip', b: -1, ra: -90, z: 'front' }, ones: 1 }),   // impact
    HM({ lean: 7, bend: 3, aF: am(.74, .06, 'grip', -1, -105, 'front'), fr: 2 })] };                                   // rebound
  // startled_v2: a jolt on 1s (off the ground, arms up, fingers spread), an overshoot, the landing, a guilty hold
  V2.startled_v2 = { loop: false, follow: true, hero: 2, keys: [
    X(WS, { fr: 2 }),
    X(WS, { root: [-.02, -.99], air: .04, tst: 1.08, shrug: .5, lean: -8, bend: -4, skew: -4, head: { tilt: -6, dx: -.02 }, expr: 'o', lB: lg(-.16, -.04, 10), lF: lg(.12, -.05, 10),
      aF: am(.60, .40, 'open', -1, -50, 'front', { splay: 1.5 }), aB: am(-.42, .36, 'open', 1, 40, 'back', { splay: 1.5 }), ones: 2 }),
    X(WS, { root: [-.03, -.99], air: .07, tst: 1.1, shrug: .6, lean: -10, bend: -5, skew: -5, head: { tilt: -8, dx: -.03 }, expr: 'o', lB: lg(-.16, -.06, 14), lF: lg(.12, -.07, 14),
      aF: am(.68, .26, 'open', -1, -66, 'front', { splay: 1.7 }), aB: am(-.48, .20, 'open', 1, 60, 'back', { splay: 1.7 }), ones: 2 }),
    X(WS, { root: [-.03, -.93], sq: [1.05, .95], tst: .94, shrug: .4, lean: -4, head: { tilt: 0 }, expr: 'notice', lB: lg(-.18, 0, -2), lF: lg(.14, 0, 2),
      aF: am(.26, .40, 'open', -1, -30, 'front', { splay: 1.3 }), aB: am(-.26, .44, 'open', 1, 30, 'back', { splay: 1.3 }), ones: 2 }),
    X(WS, { root: [-.02, -.96], shrug: .3, lean: -3, head: { tilt: 2 }, expr: 'notice', aF: am(.20, .56, 'open', -1, -20), aB: am(-.18, .60, 'open', 1, 20, 'back'), fr: 2 }),
    X(WS, { root: [-.02, -.962], shrug: .26, lean: -2, head: { tilt: 4 }, expr: 'guilty', aF: am(.16, .64, 'relax', -1, -10), aB: am(-.14, .68, 'relax', 1, 14, 'back'), fr: 8, settle: 1 })] };
  // shuffle_off_v2: small guilty steps on 2s, head down, hands low
  V2.shuffle_off_v2 = { loop: true, follow: true, stride: .1, keys: POSES.walk.keys.map(k => { const q = STEP(k, .5, .45, .35);
    return X(q, { turn: .6, lean: 8, bend: 4, shrug: .3, head: { tilt: 18, dx: .03 }, expr: 'guilty', aF: { h: [q.aF.h[0] + .16, .88], z: 'front' }, aB: { h: [q.aB.h[0] - .06, .88], z: 'back' } }); }) };
  // ---- Ep01 full production, §12: Future Sam signs on the cloud (Look B, P2). Seated (opts.seat {x, y, floor}), smear-
  // free, all on 2s, every move eased (the in-betweens sit near the extremes). The card (holdF 'card', q.cs) is held by
  // its near edge; the pen (holdB 'pen') comes across IN FRONT of the body. Card and pen are both placed from the near
  // knee (aX.kn), so the pen's tip lands on the card's line whatever the seat height; opts.aimB moves the tip anywhere.
  const FCS = 2.2;   // the card's size: 150 x 108 px at scale 1 = World's movingCard at s .5 x scale
  const FD = a => [Math.cos(a * D2R), Math.sin(a * D2R)];
  // a point on the card in a hand at angle ra (deg), from that wrist in hand sizes; cu, cv -1..1 across its width, height
  const cardPt = (ra, cu, cv) => { const d = FD(ra), n = [-d[1], d[0]], u = .52 + .47 * FCS * (1 + cu), v = .34 * FCS * cv; return [d[0] * u + n[0] * v, d[1] * u + n[1] * v]; };
  const penTip = ra => { const d = FD(ra); return [1.06 * d[0] + .02 * d[1], 1.06 * d[1] - .02 * d[0]]; };   // the kit pen's tip from the wrist
  // CARDK: the card hand, the card's centre at the near knee + c (hand sizes), at angle ra. PENK: the pen hand, its tip on
  // that card at (cu, cv) + e (hand sizes), the pen at angle ra (opts.aimB: the tip goes there, + e)
  const CARDK = (c, ra, x2) => Object.assign({ kn: 'F', ko: sub(c, cardPt(ra, 0, 0)), ra, cs: FCS, s: 'grip', b: 1, r: 0, z: 'front' }, x2);
  const PENK = (c, cra, cu, cv, e, ra, x2) => { const t = add(add(c, sub(cardPt(cra, cu, cv), cardPt(cra, 0, 0))), e || [0, 0]), w = penTip(ra).map(v => -v);
    return Object.assign({ at: 'aim', kn: 'F', ko: add(t, w), ao: add(w, e || [0, 0]), ra, s: 'grip', b: -1, r: 0, z: 'front' }, x2); };
  const KC = [-.30, -1.10], KRA = 2;   // the card on the knee: its centre, its angle
  // LAPK: the card lying flat in the lap (csy .3), its centre at the near knee + c, the palm resting on its middle
  const LAPK = (c, ra, x2) => Object.assign({ kn: 'F', ko: sub(c, FD(ra).map(v => v * .36)), ra, cs: FCS, csy: .3, cu: .06, s: 'relax', hs: 'relax', b: 1, r: 0, z: 'front' }, x2);
  const LC = [-.70, -.62];
  const SG = x2 => X(FS, X({ holdF: 'card', expr: 'happy', aF: CARDK(KC, KRA) }, x2));
  const SCL = [[-.10, -.12], [.14, -.05], [-.02, .10]];   // the scribble loop's three tip offsets (hand sizes)
  const SCRIB = (cu, i) => SG({ holdB: 'pen', lean: 7 + [0, 1, .5][i], head: { tilt: 18 + [0, 1, 2][i] }, aB: PENK(KC, KRA, cu, .6, SCL[i], 62 + [0, 4, -3][i]), fr: 1 });
  V2.catch_sign_v2 = { loop: false, hero: 10, keys: [
    X(FS, { head: { tilt: -22 }, expr: 'smile', aF: am(.44, .56, 'relax', 1, 30), fr: 3 }),                           // 0 looks up (the card drifting down)
    X(FS, { lean: -5, head: { tilt: -26 }, expr: 'smile', aF: am(.50, .34, 'open', 1, -10), fr: 2 }),                   // 1 the hand rises (near the start: eased)
    X(FS, { lean: -9, head: { tilt: -32 }, expr: 'smile', aF: am(.60, -.60, 'open', -1, -70), fr: 5 }),                 // 2 reaches up, palm open: waits
    X(FS, { lean: -8, head: { tilt: -30 }, expr: 'happy', holdF: 'card', aF: am(.60, -.54, 'grip', -1, 0, 'front', { ra: -40, cs: FCS }), fr: 2 }),   // 3 the catch
    X(FS, { lean: 2, head: { tilt: 8 }, expr: 'happy', holdF: 'card', aF: am(.52, .22, 'grip', 1, 0, 'front', { ra: -24, cs: FCS }), fr: 4 }),     // 4 brings it down, looks at it
    SG({ lean: 6, head: { tilt: 16 }, fr: 3 }),                                                                         // 5 lays it on his knee
    SG({ lean: 6, head: { tilt: 12 }, aB: am(.26, .30, 'relax', -1, -60, 'front'), fr: 2 }),                              // 6 the far hand to the vest
    SG({ lean: 5, head: { tilt: 14 }, holdB: 'pen', aB: am(.44, .22, 'grip', -1, 0, 'front', { ra: -70 }), fr: 2 }),       // 7 the pen out, across
    SG({ lean: 7, head: { tilt: 18 }, holdB: 'pen', aB: PENK(KC, KRA, -.40, .6, [0, -.25], 62), fr: 2 }),                 // 8 the pen set on the line
    SCRIB(-.30, 0), SCRIB(-.30, 1), SCRIB(-.30, 2),                                                                     // 9-11 the scribble loop
    SCRIB(.05, 0), SCRIB(.05, 1), SCRIB(.05, 2),                                                                        // 12-14 the loop, further along
    SG({ lean: 4, head: { tilt: 10 }, holdB: 'pen', aB: PENK(KC, KRA, .70, .2, [.2, -.6], 40), fr: 2 }),                 // 15 the flourish (up and off the end)
    SG({ lean: 7, head: { tilt: 18 }, holdB: 'pen', aB: PENK(KC, KRA, .72, .6, [0, 0], 66), fr: 2 }),                     // 16 the tap
    SG({ lean: 2, head: { tilt: 6 }, expr: 'serene', holdB: 'pen', aB: PENK(KC, KRA, .72, .6, [.1, -.7], 56), fr: 4 }),    // 17 pen up: satisfied
    X(FS, { lean: 1, head: { tilt: 8 }, expr: 'serene', holdF: 'card', holdB: 'pen', aF: LAPK([-.55, -.86], 5, { csy: .62, hs: 'grip' }), aB: am(.38, .50, 'grip', -1, 0, 'front', { ra: 20 }), fr: 2 }),   // 18 lowers it (eased: near the end)
    X(FS, { head: { tilt: -6 }, expr: 'serene', holdF: 'card', holdB: 'pen', aF: LAPK(LC, 9), aB: am(.34, .60, 'grip', -1, 0, 'front', { ra: 14 }), fr: 12, settle: 1 })] };   // 19 in his lap, lying flat: settled
  // the cup set down: its bottom at the saucer (opts.aimF: World's cloud saucer anchor; by default where it sits beside
  // the near knee on POPW.cloud at 1.06 x his scale) + e (hand sizes). CUPAO: the wrist from the cup's bottom (ra 0).
  const CUPAO = e => [-.96 + e[0], -.24 + e[1]], SAUCER = e => add([.37, .03], CUPAO(e));
  // ---- Ep01 full production, §14: Future Sam's tea (Look B, P3). The cup (holdF 'teacup') is held by its handle, the fist
  // to its left (ra 0), beside a stack in his lap; the pot (holdB 'teapot') in the far hand, the arm out to the right.
  // info.cupRim = the cup's rim centre, info.spout = the spout's tip (both on every drawing that holds them).
  const CUP = (h, x2) => am(h[0], h[1], 'grip', -1, 0, 'front', Object.assign({ ra: 0 }, x2));
  const POT = (h, tilt, x2) => am(h[0], h[1], 'grip', 1, 0, 'back', Object.assign({ ra: 0, potTilt: tilt, spout: -1 }, x2));
  const TA = X(FS, { holdF: 'teacup', holdB: 'teapot', lean: -3, expr: 'serene', aF: CUP([.29, .17]), aB: POT([-.24, .80], 0, { ra: -10 }) });
  const TAC = X(TA, { aF: CUP([.36, .18]) });   // accept_v2: the cup a little further out, clear of the stack
  V2.accept_v2 = { loop: false, hero: 1, keys: [
    X(TAC, { head: { tilt: 4 }, fr: 2 }),                                                                // 0 the nod goes down
    X(TAC, { lean: -2, head: { tilt: 13, dx: .02 }, expr: 'happy', fr: 3 }),                            // 1 the bottom: pleased
    X(TAC, { head: { tilt: 0 }, fr: 2 }),                                                                // 2 back up
    X(TAC, { head: { tilt: -8 }, fr: 10, settle: 1 })] };                                                // 3 rest (hold)
  const PO = [.98, -.22], PST = .12, POUR = (x2) => X(TA, X({ lean: 4, head: { tilt: 12 }, aB: POT(PO, 34, { st: PST }) }, x2));
  V2.pour_v2 = { loop: false, hero: 6, keys: [
    X(TA, { lean: 0, head: { tilt: 2 }, aB: POT([.62, .30], 0), fr: 2 }),                               // 0 the pot comes round (eased: near the start)
    X(TA, { lean: 3, head: { tilt: 8 }, aB: POT(PO, 4, { st: PST }), fr: 3 }),                          // 1 out beside the cup, level
    X(TA, { lean: 4, head: { tilt: 10 }, aB: POT(PO, 22, { st: PST }), fr: 2 }),                        // 2 tips (eased: near the end)
    POUR({ fr: 4 }),                                                                                     // 3 pouring
    POUR({ head: { tilt: 16 }, fr: 4 }),                                                                 // 4 pouring, a slow nod (loop 3-4)
    POUR({ head: { tilt: 8 }, expr: 'deadpanb', fr: 2 }),                                                // 5 FREEZE: the eye slides to camera
    POUR({ head: { tilt: 0, front: 1 }, expr: 'deadpan', fr: 18 }),                                      // 6 the head to camera: hold (18 on 2s)
    POUR({ head: { tilt: 8 }, expr: 'deadpanb', fr: 2 }),                                                // 7 the head back, the eye last
    POUR({ fr: 6 }),                                                                                     // 8 pouring, as if nothing happened
    X(TA, { lean: 3, head: { tilt: 10 }, aB: POT([.94, -.12], 4, { st: PST }), fr: 3 }),               // 9 the pot tips back up: the pour ends
    X(TA, { lean: 8, head: { tilt: 14 }, aB: POT([.92, .04], 0, { st: .06 }), aF: { at: 'aim', kn: 'F', ko: SAUCER([0, -.5]), ao: CUPAO([0, -.5]), ra: 0 }, fr: 2 }),   // 10 the cup down (eased: near the end)
    X(TA, { lean: 10, head: { tilt: 16 }, aB: POT([.92, .04], 0, { st: .06 }), aF: { at: 'aim', kn: 'F', ko: SAUCER([0, 0]), ao: CUPAO([0, 0]), ra: 0 }, fr: 3 }),         // 11 CLINK: on the saucer
    X(TA, { lean: 6, head: { tilt: 6 }, aB: POT([.92, .04], 0, { st: .06 }), aF: { at: 'aim', kn: 'F', ko: SAUCER([0, 0]), ao: CUPAO([0, 0]), ra: 0 }, fr: 8, settle: 1 })] };   // 12 settled
  // ---- Ep01 full production, §8 + §11: the guard and the cake (Look, D + F)
  // trolley_v2: a scurry on 2s (4 drawings, one step every 2) behind World's cakeTrolley, both fists on its back upright
  // (the aim points TRP: px at scale 1 from his mark, the near fist 134 up = 125 px at EP.S). One foot is always planted.
  const TRP = [101.2, -127.6], TRPB = [101.2, -161.6];
  const TGRIP = (ap, z, x2) => Object.assign({ at: 'aim', ap, ao: [-.30, 0], s: 'grip', b: -1, r: 0, ra: 0, z }, x2);
  const TRB = { turn: .8, lean: 22, arch: .04, ptilt: 0, tilt: 0, head: { tilt: -10 }, expr: 'proud', aF: TGRIP(TRP, 'front'), aB: TGRIP(TRPB, 'back') };
  // SCUR(st): the 4 legs of a scurry that travels st leg lengths a drawing (2 drawings a step, one foot always down)
  const SCUR = (st) => { const c = st / 2;
    return [{ root: [.02, -.88], lF: lg(c, -.01, -12), lB: lg(-.56, -.30, 72) },                                   // F contact
      { root: [0, -.94], head: { dy: -.01 }, lF: lg(-c, -.02, 34), lB: lg(.06, -.34, 22) },                          // F pushes off, B passes
      { root: [.02, -.88], lB: lg(c, -.01, -12), lF: lg(-.56, -.30, 72) },                                           // B contact
      { root: [0, -.94], head: { dy: -.01 }, lB: lg(-c, -.02, 34), lF: lg(.06, -.34, 22) }]; };                      // B pushes off
  V2.trolley_v2 = { loop: true, follow: true, stride: .6234, keys: SCUR(.6234).map((l, i) => X(X(TRB, l), { head: { tilt: i % 2 ? -12 : -10 }, fr: 1 })) };
  // trolley_stop_v2: on the stop drawing (Look's jolt: the trolley lurches 6 px on, then 3 back) he brakes, leaning back,
  // heels in; rebounds; settles, fists still on the upright (they come off in place_v2 as the trolley rolls away)
  const TRJ = (dx, x2) => ({ aF: TGRIP([TRP[0] + dx, TRP[1]], 'front', x2), aB: TGRIP([TRPB[0] + dx, TRPB[1]], 'back', x2) });
  V2.trolley_stop_v2 = { loop: false, follow: true, hero: 0, keys: [
    X(TRB, X(TRJ(6.45), { root: [.02, -.92], lean: 8, bend: -4, head: { tilt: -16 }, expr: 'fussy', lF: lg(.26, 0, -18), lB: lg(-.30, 0, 4), fr: 1 })),   // brakes: heels in
    X(TRB, X(TRJ(-3.2), { root: [.04, -.94], lean: 18, head: { tilt: -8 }, lF: lg(.20, 0, -4), lB: lg(-.26, 0, 4), fr: 1 })),                             // rebound
    X(TRB, X(TRJ(0), { root: [.04, -.95], lean: 12, bend: -3, head: { tilt: -18 }, lF: lg(.20, 0, 0), lB: lg(-.24, 0, 2), fr: 4, settle: 1 }))] };   // proud
  // place_v2, "the try": the plinth top is above his kepi, so he steps in, goes up on tiptoe with both arms reaching up
  // and on (both arms behind the head: the face stays clear) toward the dome coming down from out of frame, holds the
  // strain (a 2-drawing tremble) while it lands on its own at frame 24, then drops back on his heels: a fussy tug of the
  // blazer, proud. No prop. Frames: step/rise 0-7, up 8-15, hold 16-23, back on his heels 24-31, then held.
  const PV = (x2) => X(GD, x2);
  const PRC = (x, y, x2) => am(x, y, 'open', 1, -80, 'back', x2);
  const PTT = (u) => ({ root: [.16, -.96 - .07 * u], tst: 1 + .1 * u, lB: lg(-.10, -.05 * u, 42 * u), lF: lg(.40, -.05 * u, 42 * u) });   // tiptoe 0..1
  V2.place_v2 = { loop: false, follow: true, hero: 4, keys: [
    PV({ root: [-.02, -.92], tst: .96, head: { tilt: -30 }, expr: 'fussy', aF: am(.22, .56, 'relax', 1, -30, 'back'), aB: am(.14, .60, 'relax', 1, -30, 'back'), fr: 2 }),   // 0 lets go of the trolley: eyes up, the gather
    PV(X(PTT(0), { lean: -2, head: { tilt: -32 }, expr: 'fussy', aF: PRC(.34, .36), aB: PRC(.26, .40), fr: 2 })),                                     // 1 the step in
    PV(X(PTT(.5), { lean: -6, head: { tilt: -36 }, expr: 'fussy', aF: PRC(.64, -.06), aB: PRC(.56, -.02), fr: 1 })),                                   // 2 rising, the arms swing up in front (below the face)
    PV(X(PTT(.85), { lean: -8, head: { tilt: -40 }, expr: 'strain', aF: PRC(.44, -.72, { st: .08 }), aB: PRC(.36, -.70, { st: .08 }), fr: 1 })),        // 3
    PV(X(PTT(1), { lean: -9, head: { tilt: -42 }, expr: 'strain', aF: PRC(.50, -.84, { st: .16, splay: 1.3 }), aB: PRC(.42, -.84, { st: .16, splay: 1.3 }), fr: 2 })),   // 4 full stretch
    PV(X(PTT(1), { lean: -10, head: { tilt: -43 }, expr: 'strainb', aF: PRC(.52, -.83, { st: .18, splay: 1.5 }), aB: PRC(.40, -.86, { st: .18, splay: 1.5 }), fr: 1 })),   // 5 the tremble
    PV(X(PTT(1), { lean: -9, head: { tilt: -42 }, expr: 'strain', aF: PRC(.49, -.86, { st: .16, splay: 1.3 }), aB: PRC(.43, -.82, { st: .16, splay: 1.3 }), fr: 1 })),
    PV(X(PTT(1), { lean: -10, head: { tilt: -43 }, expr: 'strainb', aF: PRC(.52, -.83, { st: .18, splay: 1.5 }), aB: PRC(.40, -.86, { st: .18, splay: 1.5 }), fr: 1 })),
    PV(X(PTT(1), { lean: -9, head: { tilt: -42 }, expr: 'strain', aF: PRC(.49, -.86, { st: .16, splay: 1.3 }), aB: PRC(.43, -.82, { st: .16, splay: 1.3 }), fr: 1 })),   // 8 (the dome lands at 24)
    PV(X(PTT(0), { root: [.14, -.92], sq: [1.04, .96], tst: .96, lean: -4, head: { tilt: -30 }, expr: 'o', aF: PRC(.40, .10), aB: PRC(.32, .14), fr: 1 })),   // 9 back on his heels
    PV(X(PTT(0), { root: [.14, -.96], tst: 1.04, lean: -6, head: { tilt: -24 }, expr: 'fussy', aF: am(.16, .62, 'grip', 1, 30, 'front'), aB: am(.06, .64, 'grip', 1, 30, 'back'), fr: 1 })),   // 10 tugs the blazer
    PV(X(PTT(0), { root: [.12, -.96], lean: -10, head: { tilt: -20 }, expr: 'proud', fr: 2 })),                                                     // 11 proud
    PV(X(PTT(0), { root: [.12, -.96], lean: -9, bend: -3, head: { tilt: -21 }, expr: 'proud', fr: 8, settle: 1 }))] };                               // 12 held
  // §11, F: the empty plate under glass on the first Saturday. World's plateUnderGlass parts are drawn by the PAGE:
  // holdF 'wplate' (the plate by its near rim, level) and holdB 'wdome' (the dome hanging from its knob) draw nothing and
  // give info.propF = the plate's origin (plateUnderGlass(.., {dome: false}) there) and info.propB = the dome's rim centre
  // (glassDome there), both at opts.plateS (World's s; default .5 at EP.S x .78, i.e. .689 x scale). Draw them BEFORE the
  // figure. Built for Look's marks: the guard at x 380 facing +1, the plate's spot 127 px on (175 px at scale 1, TPS).
  const TPS = [175, 0], WK0 = .5 / .7254;
  const PGR = (dx, dy) => [TPS[0] - 85 * WK0 - .30 * 42 + dx, TPS[1] - 34 * WK0 + dy];             // the plate hand's wrist, the plate dx, dy off its spot
  const DGR = (dy, ra) => { const d = [Math.cos(ra * D2R), Math.sin(ra * D2R)];                     // the dome hand's wrist, the dome dy above its spot
    return [TPS[0] - d[0] * .30 * 42, TPS[1] - 211 * WK0 - .15 * 42 - d[1] * .30 * 42 + dy]; };
  const PLH = (w, x2) => Object.assign({ at: 'aim', ap: w, ao: [0, 0], s: 'grip', b: 1, r: 0, z: 'front', ra: 0 }, x2);
  const DMH = (w, ra, x2) => Object.assign({ at: 'aim', ap: w, ao: [0, 0], s: 'grip', b: -1, r: 0, z: 'back', ra }, x2);
  const PCARRY = { holdF: 'wplate', holdB: 'wdome', turn: .8, ptilt: 0, tilt: 0, arch: .05,
    aF: am(.42, .30, 'grip', 1, 0, 'front', { ra: 0 }), aB: am(-.64, -.50, 'grip', 1, 0, 'back', { ra: 90 }) };
  // plate_walk_v2: the walk-in, a scurry on 2s (as trolley_v2) with the plate held out on and the dome dangling behind
  V2.plate_walk_v2 = { loop: true, follow: true, stride: .5566, keys: SCUR(.5566).map((l, i) => X(X(PCARRY, l), { lean: 8, head: { tilt: i % 2 ? -14 : -12 }, expr: 'proud', fr: 1 })) };
  const PB = (x2) => X(GD, X({ holdF: 'wplate', holdB: 'wdome' }, x2));
  const SPL = { lB: lg(.04, 0, 4), lF: lg(.62, 0, -4) };   // the step in (both feet on, the front foot short of the dome)
  V2.place_plate_v2 = { loop: false, follow: true, hero: 2, keys: [
    PB({ root: [.04, -.93], lean: 8, head: { tilt: -6 }, expr: 'fussy', lB: lg(-.10, 0, -6), lF: lg(.14, 0, 6), aF: PCARRY.aF, aB: PCARRY.aB, fr: 1 }),                   // 0 arrives: a dip
    PB(X(SPL, { root: [.26, -.86], lean: 32, bend: 6, head: { tilt: 8 }, expr: 'fussy', lB: lg(-.02, -.04, 20), aF: PLH(PGR(-14, -44)), aB: am(-.66, -.46, 'grip', 1, 0, 'back', { ra: 90 }), fr: 1 })),   // 1 steps in, bows: the plate going down
    PB(X(SPL, { root: [.34, -.78], lean: 56, bend: 8, head: { tilt: 18 }, expr: 'fussy', aF: PLH(PGR(0, 0)), aB: am(-.70, -.40, 'grip', 1, 0, 'back', { ra: 90 }), fr: 2 })),   // 2 CONTACT: the plate on its spot
    PB(X(SPL, { holdF: null, root: [.34, -.82], lean: 42, bend: 6, head: { tilt: 12 }, expr: 'fussy', aF: PLH(PGR(-16, -30), { s: 'relax', ra: -30 }), aB: am(-.58, -.70, 'grip', 1, 0, 'back', { ra: 90 }), fr: 1 })),   // 3 lets go, rising; the dome comes up behind
    PB(X(SPL, { holdF: null, root: [.35, -.88], lean: 28, bend: 3, head: { tilt: 0, dx: -.03 }, expr: 'fussy', aF: am(.26, .60, 'relax', 1, -20, 'front'), aB: DMH(DGR(-50, 66), 66, { st: .16 }),
      smear: [{ limb: 'aB', from: [-.58, -.70], via: [.10, -1.0], type: 'brush', n: 4 }], fr: 1 })),                                                                // 4 the swing over (a brush smear)
    PB(X(SPL, { holdF: null, root: [.36, -.90], lean: 22, bend: 2, head: { tilt: -4, dx: -.03 }, expr: 'fussy', aF: am(.24, .62, 'relax', 1, -20, 'front'), aB: DMH(DGR(-26, 66), 66, { st: .16 }), fr: 2 })),   // 5 over the plate
    PB(X(SPL, { holdF: null, root: [.36, -.90], lean: 23, bend: 2, head: { tilt: -2, dx: -.03 }, expr: 'fussy', aF: am(.24, .62, 'relax', 1, -20, 'front'), aB: DMH(DGR(-10, 66), 66, { st: .16 }), fr: 2 })),   // 6 lowering
    PB(X(SPL, { holdF: null, root: [.36, -.90], lean: 23, bend: 2, head: { tilt: -8, dx: -.03 }, expr: 'proud', aF: am(.24, .62, 'relax', 1, -20, 'front'), aB: DMH(DGR(0, 66), 66, { st: .16 }), fr: 2 })),     // 7 CONTACT: the dome down
    PB({ holdF: null, holdB: null, root: [.24, -.94], lean: 8, head: { tilt: -6 }, expr: 'proud', lB: lg(.04, 0, 0), lF: lg(.40, -.06, 10), aF: am(.20, .66, 'relax', 1, -10, 'front'), aB: am(.40, .16, 'open', 1, -40, 'back'), fr: 1 }),   // 8 lets go, a step back
    PB({ holdF: null, holdB: null, root: [.14, -.96], lean: -6, tst: 1.04, head: { tilt: -18 }, expr: 'proud', lB: lg(.02, 0, -6), lF: lg(.28, 0, 6), fr: 1 }),            // 9 up, chest out
    PB({ holdF: null, holdB: null, root: [.14, -.96], lean: -9, bend: -3, head: { tilt: -20 }, expr: 'proud', lB: lg(.02, 0, -6), lF: lg(.28, 0, 6), fr: 4, settle: 1 })] };   // 10 proud, held
  // ---- Ep01 full production, §15: the merge (Look B, P4). stack_catch_v2: Sam, facing +1, takes the falling stack in
  // both arms (forearms under it: info.handF / handB at its bottom corners, 120-131 px apart at .93 = lapStack s .6).
  // the hands palm up under it (ra -10, the hand flipped from its default side: the fingers curl up round the bottom edge)
  const SCK = (x2) => X(SAM1, X({ turn: .34, tuck: .5, aF: am(.60, .40, 'relax', -1, -76, 'front', { ra: -10, flip: false }), aB: am(.22, .44, 'relax', -1, -76, 'back', { ra: -10, flip: true }) }, x2));
  const SC0 = { root: [0, -.975], lean: -4, aF: { h: [.32, .44] }, aB: { h: [.10, .40] } };   // stack_catch_v2 0 = cloud_stand_v2 2 but the head
  V2.stack_catch_v2 = { loop: false, follow: true, hero: 1, keys: [
    SCK(X(SC0, { head: { tilt: -18, dx: .02 }, expr: 'notice', fr: 2 })),                       // 0 arms out as if holding it already, looking up
    SCK({ root: [0, -.90], sq: [1.06, .93], tst: .95, lean: 6, shrug: .4, head: { tilt: 16, nl: .5 }, expr: 'strain', lB: lg(-.16, 0, -2), lF: lg(.14, 0, 3), aF: { h: [0.36, 0.54] }, aB: { h: [0.14, 0.50] }, ones: 2 }),   // 1 IMPACT (1s)
    SCK({ root: [0, -.86], sq: [1.04, .95], tst: .94, lean: 8, shrug: .45, head: { tilt: 20, nl: .55 }, expr: 'strainb', lB: lg(-.18, 0, -2), lF: lg(.16, 0, 3), aF: { h: [0.36, 0.60] }, aB: { h: [0.14, 0.56] }, ones: 2 }),   // 2 the knees buckle
    SCK({ root: [-.04, -.94], lean: -10, skew: -3, shrug: .3, head: { tilt: 2, dx: -.03 }, expr: 'o', lB: lg(-.20, 0, -4), lF: lg(.12, 0, 2), aF: { h: [0.30, 0.38] }, aB: { h: [0.08, 0.32] }, fr: 2 }),   // 3 teeters back
    SCK({ root: [.04, -.94], lean: 10, skew: 3, shrug: .3, head: { tilt: 12, dx: .02 }, expr: 'o', lB: lg(-.14, -.03, 16), lF: lg(.22, 0, -2), aF: { h: [0.42, 0.50] }, aB: { h: [0.20, 0.44] }, fr: 2 }),   // 4 teeters forward
    SCK({ root: [-.01, -.955], lean: -5, skew: -1, shrug: .25, head: { tilt: 4, dx: -.02 }, expr: 'meh', lB: lg(-.16, 0, -2), lF: lg(.16, 0, 3), aF: { h: [0.34, 0.42] }, aB: { h: [0.12, 0.36] }, fr: 2 }),   // 5 a smaller one back
    SCK({ root: [0, -.96], lean: -6, shrug: .22, head: { tilt: 6, dx: -.06 }, expr: 'meh', lB: lg(-.16, 0, -2), lF: lg(.16, 0, 3), aF: { h: [0.36, 0.44] }, aB: { h: [0.14, 0.38] }, fr: 12, settle: 1 })] };   // 6 settled, buried
  // cloud_stand_v2: Future Sam gets up on his cloud with the lap stack in both arms (forearms under it: handF / handB at
  // its bottom, 83-121 px apart at .93 under lapStack s .42, 84 wide). Pass opts.seat (the cloud's seat): drawing 0 sits on it,
  // 1-2 stand ON it (def.seatStand: the feet at the seat point). Drawing 2 = stack_catch_v2's drawing 0 but the head.
  V2.cloud_stand_v2 = { loop: false, seatStand: true, hero: 2, keys: [
    X(FS, { lean: 0, head: { tilt: 4 }, expr: 'serene', aF: { kn: 'F', ko: [-.45, -.40], s: 'relax', b: -1, r: -76, z: 'front' }, aB: { kn: 'F', ko: [-1.70, -.40], s: 'relax', b: -1, r: -76, z: 'back' }, fr: 2 }),   // 0 gathers the stack
    SCK({ root: [-.02, -.75], lean: 16, bend: 6, head: { tilt: -4, dx: -.05 }, expr: 'serene', lB: lg(-.24, 0, 6), lF: lg(.20, 0, -4), aF: { h: [.36, .56] }, aB: { h: [.18, .52] }, fr: 2 }),   // 1 rising, a crouch on the cloud
    SCK(X(SC0, { head: { tilt: -2, dx: .02 }, expr: 'serene', fr: 8, settle: 1 }))] };   // 2 standing, holding it
  // ---- Ep01 full production, §11 3E: Sam shoves the café block Saturday to Saturday (Look, E). Facing +1, EP.S x .78.
  // Each push carries him one tile (PBT = 355 px at .7254 = 489.4 at scale 1) INSIDE the drawings: keep the mark fixed for
  // a push (mark = the block's left face before it - PBR x scale) and move it on by 355 for the next. Palms flat on the
  // block's left face (aimed: ap = the palm's centre at scale 1 from the mark, info at the palm: hi 'palm'), PBY up; the
  // face is PBS on in the shove drawing (act 3's 3-drawing easeOut: 197 of the 355 px on the first), past his hands in the
  // follow-through, and back under them from the arrival.
  const PBR = 340, PBT = 355 / .7254, PBS = 197.2 / .7254, PBL = PBT / 318, PBYF = -138, PBYB = -144;
  const PBP = (x, y, z, x2) => Object.assign({ at: 'aim', ap: [x, y], ao: [-.18, .30], s: 'palm', b: -1, r: 0, ra: -84, hi: 'palm', z }, x2);
  const PB2 = (x, x2) => ({ aF: PBP(x, PBYF, 'front', x2), aB: PBP(x, PBYB, 'back', x2) });
  const PBK = (x2) => X(SAM1, X({ turn: .5, tuck: .3, ptilt: 0, tilt: 0 }, x2));
  const PBH = (dx, x2) => PBK(X({ root: [.10 + dx, -.66], lean: 62, bend: 4, head: { tilt: 4, dx: .04 }, expr: 'strain',
    lB: lg(-.32 + dx, 0, 12), lF: lg(.26 + dx, 0, -4) }, X(PB2(PBR + dx * 318), x2)));   // hands on the face, the stance (dx: leg units on)
  V2.push_block_v2 = { loop: false, follow: true, hero: 2, tired: { lean: 3, head: 5, drop: .01, shrug: .05 }, travel: PBL, keys: [
    PBH(0, { fr: 1 }),                                                                                                  // 0 ready: hands on the face
    PBK({ root: [.02, -.60], lean: 64, bend: 6, sq: [1.02, .98], head: { tilt: 8, dx: .04 }, expr: 'strain', lB: lg(-.32, 0, 16), lF: lg(.26, 0, -6), ...PB2(PBR), fr: 2 }),   // 1 SET: sinks back and down, elbows in
    PBK({ root: [.75, -.62], lean: 70, tst: 1.04, head: { tilt: 0, dx: .05 }, expr: 'strainb', lB: lg(.08, -.12, 50), lF: lg(.98, -.06, -14), ...PB2(PBR + PBS, { st: .08 }), ones: 2, fol: .3 }),   // 2 SHOVE (1s)
    PBK({ root: [1.0, -.76], lean: 48, head: { tilt: -2 }, expr: 'o', lB: lg(.55, -.14, 30), lF: lg(1.05, 0, 0), aF: am(.82, .40, 'palm', -1, -40, 'front'), aB: am(.72, .46, 'palm', -1, -40, 'back'), ones: 2, fol: .3 }),   // 3 follow-through: the block leaves his hands
    PBK({ root: [1.25, -.82], lean: 36, head: { tilt: 2 }, expr: 'meh', lB: lg(PBL - .32, 0, 6), lF: lg(1.05, -.02, 24), aF: am(.70, .52, 'palm', -1, -50, 'front'), aB: am(.58, .60, 'palm', -1, -50, 'back'), fr: 2, fol: .3 }),   // 4 a step after it
    PBK({ root: [1.48, -.78], lean: 46, head: { tilt: 4 }, expr: 'meh', lB: lg(PBL - .32, 0, 6), lF: lg(1.58, -.10, -10), ...PB2(PBR + PBT - 64, { ap: [PBR + PBT - 64, -172], ra: -66 }), fr: 2, fol: .3 }),   // 5 the second step, the hands coming in, just short
    PBH(PBL, { root: [PBL + .12, -.64], lean: 64, sq: [1.02, .98], fr: 1 }),                                          // 6 ARRIVE: the hands land on the face
    PBH(PBL, { head: { tilt: 10 }, expr: 'meh', fr: 4 }),                                                               // 7 hold (= 0, one tile on)
    PBH(PBL, { shrug: .12, head: { tilt: 14 }, expr: 'meh', fr: 2 }),                                                    // 8 a breath
    PBH(PBL, { head: { tilt: 10 }, expr: 'meh', fr: 8, settle: 1 })] };                                                // 9 hold
  // push_end_v2: the last push. Play it after push_block_v2's drawing 3 (from the shove + 4 frames), at the same mark: the
  // block has gone over the end, so he brakes, catches himself short of the edge and straightens up, standing (root 1.48
  // leg on: x = mark + 1.48 x 318 x scale, where the next pose, e.g. look_up, takes over at its own mark).
  V2.push_end_v2 = { loop: false, follow: true, hero: 3, keys: [
    PBK({ root: [1.16, -.84], lean: 22, head: { tilt: -4 }, expr: 'o', lB: lg(1.30, -.06, 10), lF: lg(1.05, 0, 18), aF: am(.74, .30, 'open', -1, -40, 'front'), aB: am(.50, .62, 'open', -1, -40, 'back'), fr: 2, fol: .3 }),   // 0 brakes: a step after it
    PBK({ root: [1.40, -.90], lean: -10, skew: -3, head: { tilt: -10, dx: -.03 }, expr: 'o', lB: lg(1.30, 0, 4), lF: lg(1.66, -.02, -10), aF: am(.56, -.30, 'open', -1, -30, 'front'), aB: am(-.50, .40, 'open', 1, 20, 'back'), fr: 2, fol: .5 }),   // 1 catches himself, short of the edge: arms out
    PBK({ root: [1.47, -.96], lean: -3, head: { tilt: 8 }, expr: 'meh', lB: lg(1.34, 0, -2), lF: lg(1.62, 0, 3), aF: am(.10, .86, 'relax', -1, 4, 'front'), aB: am(-.06, .90, 'relax', -1, 2, 'back'), fr: 2 }),   // 2 straightens up, the arms come down
    PBK({ root: [1.48, -.975], lean: 0, turn: .3, tuck: .7, head: { tilt: 10, dx: .03 }, expr: 'meh', lB: lg(1.35, 0, -2), lF: lg(1.59, 0, 3), aF: am(-.02, .95, 'relax', -1, 2, 'front'), aB: am(-.05, .95, 'relax', -1, 2, 'back'), fr: 6, settle: 1 })] };   // 3 standing, looking at where it went
  // look_up_v2 (Ep01 v2 fix, act 3F): Sam at his own mark (push_end_v2 3's stance there), the arms hanging loose, tips his
  // chin up at the enormous month as it unfolds behind and above him. Not the guard's look_up (hands behind the back).
  const LUK = (x2) => X(SAM1, X({ root: [0, -.975], turn: .3, tuck: .7, lB: lg(-.13, 0, -2), lF: lg(.11, 0, 3),
    aF: am(-.02, .95, 'relax', -1, 2, 'front'), aB: am(-.05, .95, 'relax', -1, 2, 'back') }, x2));
  V2.look_up_v2 = { loop: false, follow: true, hero: 4, keys: [
    LUK({ head: { tilt: 10, dx: .03 }, expr: 'meh', fr: 3 }),                                                                     // 0 = push_end_v2 3
    LUK({ head: { tilt: -4, dx: .02 }, shrug: .04, expr: 'notice', fr: 2 }),                                                       // 1 the eyes go up
    LUK({ root: [-.005, -.978], lean: -2, head: { tilt: -20, dx: .01 }, shrug: .06, expr: 'notice',
      aF: am(.0, .95, 'relax', -1, 0, 'front'), aB: am(-.07, .95, 'relax', -1, 4, 'back'), fr: 2 }),                              // 2 the chin comes up
    LUK({ root: [-.01, -.982], lean: -5, head: { tilt: -36, dx: 0 }, shrug: .08, tst: 1.01, expr: 'o',
      aF: am(.02, .95, 'relax', -1, -2, 'front'), aB: am(-.09, .94, 'relax', -1, 6, 'back'), fr: 3 }),                             // 3 all the way up (a touch past)
    LUK({ root: [-.008, -.98], lean: -4, head: { tilt: -32, dx: .005 }, shrug: .05, expr: 'notice',
      aF: am(.01, .95, 'relax', -1, -1, 'front'), aB: am(-.08, .95, 'relax', -1, 5, 'back'), fr: 10, settle: 1 }),                // 4 takes it in (held)
    LUK({ root: [-.008, -.977], lean: -4, head: { tilt: -33, dx: .005 }, shrug: .09, tst: 1.012, expr: 'notice',
      aF: am(.01, .95, 'relax', -1, -1, 'front'), aB: am(-.08, .95, 'relax', -1, 5, 'back'), fr: 3 }),                             // 5 a breath in
    LUK({ root: [-.008, -.981], lean: -4, head: { tilt: -31, dx: .005 }, shrug: .03, expr: 'blank',
      aF: am(.01, .95, 'relax', -1, -1, 'front'), aB: am(-.08, .95, 'relax', -1, 5, 'back'), fr: 12, settle: 1 })] };             // 6 out: small under it (held)
  // polish_v2 (Ep01 §19, act 3C, Look): the guard, the café's attendant, polishes the counter bell for customers who
  // don't come. Facing -1 beside the bell; opts.aimF / aimB on the dome. The near glove rubs small circles (4 drawings
  // a circle, on 2s), the far one steadies the dome; after the third circle a hopeful glance off behind him (head.flip:
  // over the near shoulder, toward where customers would come from), then back to the bell. Loop.
  // Built at Look's 3C mark: (1492, 770), scale EP.S x .75 (.6975), the bell POPW.counterBell(1385, 700, .8): the keys'
  // own aim points (ap) are opts.aimF (1400, 668) and aimB (1372, 676) there, so the call needs no aims (the far glove
  // stops at its reach, about (1410, 671)); pass opts.aimF / aimB to move the gloves (the wrists go there + ao, hand sizes).
  const PAF = [131.9, -146.2], PAB = [172.0, -134.8];
  const PLF = (o) => ({ at: 'aim', ap: PAF, ao: o, s: 'palm', b: -1, r: -28, z: 'front' });
  const PLB = (o) => ({ at: 'aim', ap: PAB, ao: o, s: 'palm', b: -1, r: -36, z: 'back' });
  const POL = (x2) => X(GD, X({ turn: .6, root: [0, -.95], lean: 10, bend: 4, arch: 0, ptilt: 2, tilt: 0, head: { tilt: 22, dx: .03 }, expr: 'calm',
    lB: lg(-.10, 0, -6), lF: lg(.10, 0, 8), aB: PLB([-.55, .05]) }, x2));
  const PCIR = [[.34, .04], [.04, -.30], [-.30, .0], [.0, .32]];   // the near glove's circle (ao offsets, hand sizes, about PC0)
  const PC0 = [-.5, .1];
  const PRUB = i => { const c = PCIR[i % 4], u = [.004, 0, -.004, 0][i % 4];
    return POL({ root: [u, -.95 + (i % 2 ? .002 : 0)], aF: PLF([PC0[0] + c[0], PC0[1] + c[1]]), aB: PLB([-.55 + c[0] * .12, .05 + c[1] * .12]), fr: 1 }); };
  V2.polish_v2 = { loop: true, follow: true, hero: 0, keys: [0, 1, 2, 3, 0, 1, 2, 3, 0, 1, 2, 3].map(PRUB).concat([
    POL({ root: [0, -.953], lean: 9, head: { tilt: 4, front: .5 }, expr: 'notice', aF: PLF(PC0), fr: 1 }),                                    // 12 the head comes round
    POL({ root: [-.005, -.957], lean: 6, bend: 3, head: { tilt: -6, flip: true, fx: .04 }, expr: 'hopeful', aF: PLF(PC0), fr: 4 }),               // 13 anyone? (held)
    POL({ root: [-.004, -.955], lean: 7, bend: 3, head: { tilt: 2, flip: true, fx: .04 }, expr: 'wistful', aF: PLF(PC0), fr: 3 }),                // 14 no one
    POL({ root: [0, -.952], lean: 10, head: { tilt: 10, front: .5 }, expr: 'deadpan', aF: PLF(PC0), fr: 1 })]) };                               // 15 back to the bell
  V2.polish_rub_v2 = { loop: true, follow: true, hero: 0, keys: [0, 1, 2, 3].map(PRUB) };   // the circles alone (= polish_v2 0-3)
  // ---- Ep01 §18 (Look B, act 5 G1/G2): Tuesday. Calm, no guilt. Staged in World's wardrobe master at scale 1 (box
  // 'closed' on the dresser, the pair inside at SHOE_SPOT (960, 606.9)), Sam facing -1 at EP01.SAM_SCALE .93, in socks.
  // tuesday_go_v2 plays at WA.mark (1520, 930) and ends with his root on the lid mark TG.M (1170, 930); lid_open_v2 and
  // lift_v2 play AT the lid mark. Aims are set px from the mark they play at (TGP), so the hands land on World's points:
  // the closed lid's front (953.8, 588.7), the lid front as the lid opens (POPW.shoeBox lid .45: (962.4, 513.8), 1:
  // (987.5, 465.9)), the pair's laces in the box (near shoe (960, 560.9), far shoe (978, 542.7) = SHOE_SPOT + World's
  // display-pair laces (0, -46) / (18, -64.2) at s 1). opts.aimF / aimB still override any of them.
  const TG = { M0: 1520, M: 1170, S: .93, L: 318 * .93 };
  TG.T = (TG.M0 - TG.M) / TG.L;                                            // the walk's travel in legs (1.1835)
  const TGP = (m, X, Y) => [(m - X) / TG.S, (Y - 930) / TG.S];             // a set point -> ap from mark m (facing -1)
  const TGA = (X, Y, ao, x2) => Object.assign({ at: 'aim', ap: TGP(TG.M, X, Y), ao, s: 'grip', b: -1, r: 0, ra: 0, hi: 'aim', z: 'front' }, x2);   // from the lid mark
  const TGK = (x2) => X(SAM1, X({ turn: .36, tuck: .55, expr: 'calm', lF: lg(-.30, 0, -4), lB: lg(.26, 0, 6) }, x2));   // the stance at the lid mark
  const TGH = (dx) => ({ aF: am(-.04 + dx, .94, 'relax', -1, 4), aB: am(-.06 - dx, .94, 'relax', -1, 3, 'back') });   // arms hanging, a small swing
  const TGF = (x, y, a) => lg(TG.T + x, y || 0, a || 0);                    // a foot relative to the lid mark (in tuesday_go_v2's frame)
  // the held pair: the front hand on the near shoe's laces; info.pairHeld = the pair's ground point (POPW.shoes 'display',
  // at s = the wardrobe's scale: the box draws it at s 1) = handF + (0, 46) set px; the back hand on the far shoe's laces
  const PRL = [0, 46 / TG.S], PRB = [-18 / TG.S, -64.2 / TG.S];            // local offsets: near laces -> ground; ground -> far laces
  const PAIR2 = (gx, gy, x2F, x2B) => {   // both hands on a pair whose ground point is at set px (gx, gy)
    const g0 = TGP(TG.M, gx, gy), nF = [g0[0], g0[1] - PRL[1]], nB = add(g0, PRB);
    return { aF: Object.assign({ at: 'aim', ap: nF, ao: [-.30, -.42], s: 'grip', b: -1, r: 0, ra: 52, hi: 'aim', po: PRL, z: 'front' }, x2F),
      aB: Object.assign({ at: 'aim', ap: nB, ao: [-.34, -.40], s: 'grip', b: -1, r: 0, ra: 56, hi: 'aim', z: 'back' }, x2B) };
  };
  // ... or cradled at his chest: the palms up under the soles (the near hand under the near shoe's sole, the far one
  // under the far shoe), info.handF = just under the near sole
  const PAIRC = (gx, gy, x2F, x2B) => {
    const nF = TGP(TG.M, gx + 2, gy + 6), nB = TGP(TG.M, gx + 34, gy - 14);
    return { aF: Object.assign({ at: 'aim', ap: nF, ao: [-.34, .04], s: 'relax', b: -1, r: 0, ra: -8, flip: false, hi: 'aim', po: sub(TGP(TG.M, gx, gy), nF), z: 'front' }, x2F),
      aB: Object.assign({ at: 'aim', ap: nB, ao: [-.34, .04], s: 'relax', b: -1, r: 0, ra: -8, flip: true, hi: 'aim', z: 'back' }, x2B) };
  };
  V2.tuesday_go_v2 = { loop: false, follow: true, hero: 10, travel: TG.T, keys: [
    X(SAM1, { expr: 'calm', fr: 4 }),                                                                                                   // 0 (= stand_v2 0, calm)
    X(SAM1, { head: { tilt: 12, dx: .04 }, expr: 'calm', fr: 2 }),                                                                      // 1 the eyes go to the box
    X(SAM1, { head: { tilt: 17, dx: .05 }, shrug: .06, tst: 1.01, expr: 'calm', fr: 4 }),                                                // 2 on it: a breath in
    X(SAM1, { head: { tilt: 16, dx: .05 }, expr: 'calm', fr: 6, settle: 1 }),                                                            // 3 held: he decides
    X(SAM1, X(TGH(-.12), { root: [.06, -.975], lean: 3, head: { tilt: 14, dx: .04 }, expr: 'calm', lB: lg(-.13, 0, -2), lF: lg(.26, -.07, -12), fr: 2 })),   // 4 the near foot lifts
    X(SAM1, X(TGH(-.24), { root: [.30, -.955], lean: 5, head: { tilt: 13, dx: .04 }, expr: 'calm', lB: lg(-.13, -.02, 14), lF: lg(.66, -.06, -8), fr: 2 })),  // 5 step 1, in the air
    X(SAM1, X(TGH(-.30), { root: [.46, -.94], lean: 4, head: { tilt: 14, dx: .04 }, expr: 'calm', lB: lg(-.10, -.04, 26), lF: TGF(-.30, 0, -8), fr: 2 })),    // 6 step 1 lands
    X(SAM1, X(TGH(.12), { root: [.80, -.985], lean: 6, head: { tilt: 15, dx: .04 }, expr: 'calm', lF: TGF(-.30), lB: lg(.78, -.10, -6), fr: 2 })),            // 7 passing
    X(SAM1, { root: [1.06, -.95], lean: 8, head: { tilt: 18, dx: .05 }, expr: 'calm', lF: TGF(-.30, -.02, 16), lB: TGF(.26, 0, -6),
      aF: { at: 'aim', ap: TGP(TG.M0, 1075, 604), ao: [-.55, .14], s: 'relax', b: -1, r: 0, ra: -14, hi: 'aim', z: 'front' }, aB: am(-.18, .90, 'relax', -1, 8, 'back'), fr: 2 }),   // 8 step 2 lands; the hand comes up beside the box (clear of it)
    X(SAM1, { root: [TG.T - .01, -.965], lean: 11, bend: 3, turn: .36, tuck: .55, head: { tilt: 20, dx: .05 }, expr: 'calm', lF: TGF(-.30, 0, -4), lB: TGF(.26, 0, 6),
      aF: { at: 'aim', ap: TGP(TG.M0, 962, 568), ao: [-.62, .14], s: 'relax', b: -1, r: 0, ra: -8, hi: 'aim', z: 'front' }, aB: am(-.06, .94, 'relax', -1, 3, 'back'), fr: 2 }),   // 9 arrives
    X(SAM1, { root: [TG.T, -.97], lean: 10, bend: 4, turn: .36, tuck: .55, head: { tilt: 21, dx: .05 }, expr: 'calm', lF: TGF(-.30, 0, -4), lB: TGF(.26, 0, 6),
      aF: { at: 'aim', ap: TGP(TG.M0, 953.8, 590), ao: [-.62, .10], s: 'grip', b: -1, r: 0, ra: -10, hi: 'aim', z: 'front' }, aB: am(-.06, .94, 'relax', -1, 3, 'back'), fr: 8, settle: 1 })] };   // 10 the hand on the lid
  // lid_open_v2, at the lid mark: the fingers under the lid's front, it lifts back. Drive World's lid from the drawing:
  // lid 0, .45, 1, 1, 1 (TG.lid); info.handF = the lid front on 0-2
  TG.lid = [0, .45, 1, 1, 1];
  V2.lid_open_v2 = { loop: false, follow: true, hero: 2, keys: [
    TGK({ root: [0, -.968], lean: 10, bend: 4, shrug: .04, head: { tilt: 21, dx: .05 }, aF: TGA(953.8, 591, [-.62, .12], { ra: -12 }), aB: am(-.06, .94, 'relax', -1, 3, 'back'), fr: 2 }),       // 0 fingers under the lip
    TGK({ root: [0, -.975], lean: 8, bend: 3, head: { tilt: 12, dx: .05 }, aF: TGA(962.4, 513.8, [-.50, .34], { ra: -38 }), aB: am(-.04, .94, 'relax', -1, 4, 'back'), fr: 2 }),                  // 1 lifting (lid .45)
    TGK({ root: [0, -.98], lean: 7, bend: 2, tst: 1.02, head: { tilt: 8, dx: .05 }, aF: TGA(987.5, 465.9, [-.22, .58], { s: 'relax', ra: -72 }), aB: am(-.04, .94, 'relax', -1, 4, 'back'), fr: 2 }),   // 2 pushed back (lid 1)
    TGK({ root: [0, -.975], lean: 8, bend: 3, head: { tilt: 18, dx: .05 }, aF: TGA(1046, 596, [-.55, .16], { s: 'relax', ra: 10 }), aB: am(-.05, .94, 'relax', -1, 3, 'back'), fr: 2 }),   // 3 lets go
    TGK({ root: [0, -.972], lean: 9, bend: 3, head: { tilt: 23, dx: .05 }, aF: TGA(1072, 632, [-.50, .02], { s: 'relax', ra: 6 }), aB: am(-.05, .94, 'relax', -1, 3, 'back'), fr: 8, settle: 1 })] };   // 4 a hand on the dresser top; looks in
  // lift_v2, at the lid mark (lid 1): he leans in, both hands go in, a held CONTACT (6 frames: the first touch, the
  // 00:26 hand-short resolved), the pair comes up to his chest and he looks at it. Small and private, no grin. Drawings
  // 0-3 the pair is World's (in the box, contents 'shoes'); from 4 the page draws it in his hands (contents 'empty'):
  // holdF as a function gets arg.pair, or info.pairHeld, = its ground point for POPW.shoes(g, x, y, k, {pose: 'display'})
  // (k = the wardrobe's scale), drawn between his far hand and his near hand. info.handF / handB = the near / far shoe's
  // laces (on 3, exactly World's: (960, 560.9) / (978, 542.7)).
  V2.lid_open_v2.lid = TG.lid;   // POPP._POSES.lid_open_v2.lid[drawing] = the lid value for POPW.wardrobe {box}
  V2.lift_v2 = { loop: false, follow: true, hero: 3, keys: [
    TGK({ root: [0, -.965], lean: 14, bend: 4, head: { tilt: 26, dx: .06 }, aF: TGA(1068, 632, [-.50, .02], { s: 'relax', ra: 6 }), aB: am(-.04, .94, 'relax', -1, 3, 'back'), fr: 4 }),   // 0 leans in a touch
    TGK(X(PAIR2(1012, 592, { s: 'open', ra: 26 }, { s: 'open', ra: 30 }), { root: [0, -.962], lean: 15, bend: 5, head: { tilt: 26, dx: .06 }, fr: 2 })),                     // 1 both hands go in
    TGK(X(PAIR2(960, 586, { s: 'open', ra: 40 }, { s: 'open', ra: 44 }), { root: [0, -.96], lean: 16, bend: 5, head: { tilt: 27, dx: .06 }, fr: 2 })),                     // 2 hovering, just over the pair
    TGK(X(PAIR2(960, 606.9), { root: [0, -.958], lean: 16, bend: 5, sq: [1.01, .99], head: { tilt: 28, dx: .06 }, fr: 3 })),                                              // 3 CONTACT (6 frames)
    TGK(X(PAIR2(972, 560, { ra: 40 }, { ra: 44 }), { root: [0, -.97], lean: 11, bend: 3, head: { tilt: 26, dx: .06 }, fr: 2 })),                                           // 4 up out of the box
    TGK(X(PAIR2(1030, 550, { ra: 24 }, { ra: 28 }), { root: [0, -.978], lean: 5, bend: 1, head: { tilt: 24, dx: .05 }, fr: 2 })),                                          // 5 toward him
    TGK(X(PAIRC(1058, 566), { root: [0, -.982], lean: 3, tuck: .65, head: { tilt: 28, dx: .04 }, fr: 4 })),                                                               // 6 at his chest, cradled
    TGK(X(PAIRC(1059, 564), { root: [0, -.984], lean: 3, tuck: .7, shrug: -.03, head: { tilt: 31, dx: .04 }, fr: 12, settle: 1 }))] };                                     // 7 he looks at it (held)
  // lace_v2 (§18, G1b/G3): seated on the bench (opts.seat, facing +1, shoes 'yellow'), he laces the far foot's shoe (B),
  // then the near one (F): reach, pinch the ends, pull them snug, cross, the loop, through, THE BOW PULL (on 1s), a pat;
  // over to the other shoe; the same; a hand on each. Hero shoes on (World's POPW.shoe), the hem lifted (HERO.hem); each
  // drawing carries its laces {B, F} (opts.shoeLaces overrides). 'held' = the ends (or, in the bow pull, the loops) in
  // his hands: the page draws them from info.shoeB / shoeF .knot to info.handF / handB (both at the palms here), a sag
  // while pinched, straight when pulled (lace_v2.taut lists those drawings). Hands: foot-relative (ft / fo) at the
  // hero shoe's knot (LKN, hand sizes from the ankle point).
  const LKN = [.308, -.41];
  const LK = X(SB, { turn: .45, lean: 36, arch: .14, head: { tilt: 28, dx: .04 }, expr: 'calm', lF: lg(.12, 0, 0, 1), lB: lg(.52, 0, -4, 1, { r: .7 }) });
  const LH = (ft, d, s, r, z) => ({ ft, fo: [LKN[0] + d[0], LKN[1] + d[1]], s, b: 1, r, z, hi: 'palm' });
  const LCY = (ft, other, tied) => {   // one shoe: 9 drawings
    const L = st => ft === 'B' ? { B: st, F: other } : { B: other, F: st }, tl = ft === 'F' ? -2 : 0;
    return [
      X(LK, { lean: 34, head: { tilt: 26 + tl }, laces: L('loose'), aF: LH(ft, [.16, -.40], 'open', -40, 'front'), aB: LH(ft, [-.18, -.42], 'open', -20, 'back'), fr: 2 }),      // reach
      X(LK, { lean: 37, head: { tilt: 29 + tl }, laces: L('held'), aF: LH(ft, [.08, -.10], 'grip', -30, 'front'), aB: LH(ft, [-.10, -.12], 'grip', -20, 'back'), fr: 2 }),     // pinch the ends
      X(LK, { lean: 33, head: { tilt: 26 + tl }, shrug: .06, laces: L('held'), aF: LH(ft, [.30, -.52], 'fist', -50, 'front'), aB: LH(ft, [-.26, -.50], 'fist', -10, 'back'), fr: 2 }),   // pull them snug
      X(LK, { lean: 37, head: { tilt: 30 + tl }, laces: L('held'), aF: LH(ft, [.06, -.24], 'grip', -40, 'front'), aB: LH(ft, [-.02, -.30], 'grip', -20, 'back'), fr: 2 }),     // cross, the first knot
      X(LK, { lean: 37, head: { tilt: 30 + tl }, laces: L('loop'), aF: LH(ft, [.14, -.30], 'grip', -50, 'front'), aB: LH(ft, [-.12, -.18], 'grip', -10, 'back'), fr: 2 }),      // the loop
      X(LK, { lean: 38, head: { tilt: 31 + tl }, laces: L('loop'), aF: LH(ft, [.12, -.28], 'grip', -50, 'front'), aB: LH(ft, [.02, -.16], 'grip', -30, 'back'), fr: 2 }),       // through
      X(LK, { lean: 35, head: { tilt: 28 + tl }, sq: [1.01, .99], laces: L('held'), aF: LH(ft, [.36, -.44], 'fist', -60, 'front'), aB: LH(ft, [-.28, -.40], 'fist', 0, 'back'), ones: 2 }),    // THE BOW PULL (1s)
      X(LK, { lean: 33, head: { tilt: 26 + tl }, shrug: .05, laces: L('held'), aF: LH(ft, [.50, -.60], 'fist', -70, 'front'), aB: LH(ft, [-.38, -.56], 'fist', 6, 'back'), ones: 2 }),   // pulled tight (1s): the loops still in his fists
      X(LK, { lean: 35, head: { tilt: 27 + tl }, laces: L('tied'), aF: LH(ft, [.16, -.08], 'relax', -20, 'front'), aB: LH(ft, [-.12, -.06], 'relax', -10, 'back'), fr: 3 })];   // a pat
  };
  V2.lace_v2 = { loop: false, follow: true, heroShoes: true, hero: 6, keys: [].concat(
    LCY('B', 'loose'),
    [X(LK, { lean: 32, head: { tilt: 24 }, laces: { B: 'tied', F: 'loose' }, aF: LH('F', [.30, -.70], 'open', -40, 'front'), aB: LH('F', [-.10, -.72], 'open', -20, 'back'), fr: 2 })],   // over to the other shoe
    LCY('F', 'tied'),
    [X(LK, { lean: 24, arch: .1, head: { tilt: 24 }, laces: { B: 'tied', F: 'tied' }, aF: { kn: 'F', ko: [.1, -.35], s: 'relax', b: 1, r: -10, z: 'front' }, aB: { kn: 'B', ko: [0, -.35], s: 'relax', b: 1, r: -10, z: 'back' }, fr: 8, settle: 1 })]) };   // hands on his knees: done, a look at them
  V2.lace_v2.taut = [2, 6, 7, 12, 16, 17];   // the 'held' drawings where the ends are pulled straight (the rest sag): snug, and the bow pull
  Object.assign(POSES, V2); V2_NAMES.push(...Object.keys(V2));

  // ------------------------------------------------------------------ skeleton
  const FORK = { back: .35, len: 1.18, tip: 1.5 };            // fork geometry in hand sizes from the wrist
  function skeleton(ch, p, env) {
    env = env || {};
    const L = ch.leg, A = ch.arm, S_A = A, T = ch.torso * (p.tsy || 1);
    const turn = p.turn == null ? .2 : p.turn;
    const rn = p.root || [0, -.97];
    const root = p.seat && env.seatH != null ? [rn[0] * L, -env.seatH - ch.legW.thigh * .5 + (rn[1] || 0) * L] : [rn[0] * L, rn[1] * L - ch.ankle];
    const lean = (p.lean || 0) * D2R;
    const up = [Math.sin(lean), -Math.cos(lean)], fw = [Math.cos(lean), Math.sin(lean)];
    // v2 bend (deg): the spine CURVES (pelvis at lean, chest at lean + bend) instead of only rotating
    const bend = p.bend ? p.bend * D2R : 0, lt = lean + bend;
    const upT = bend ? [Math.sin(lt), -Math.cos(lt)] : up, fwT = bend ? [Math.cos(lt), Math.sin(lt)] : fw;
    const chest = bend ? add(add(root, mul(up, T * .5)), mul(upT, T * .5)) : add(root, mul(up, T));
    const mid = add(lerp2(root, chest, .5), mul(fw, (p.arch || 0) * T));
    const ctl = bend ? add(add(root, mul(up, T * .5)), mul(fw, 2 * (p.arch || 0) * T)) : sub(mul(mid, 2), mul(add(root, chest), .5));
    const t0 = norm(sub(ctl, root)), t1 = norm(sub(chest, ctl));
    const spine = s => s < 0 ? add(root, mul(t0, s * T)) : s > 1 ? add(chest, mul(t1, (s - 1) * T)) : quad(root, ctl, chest, s);
    const stan = s => s <= 0 ? t0 : s >= 1 ? t1 : norm(sub(quad(root, ctl, chest, Math.min(1, s + .02)), quad(root, ctl, chest, Math.max(0, s - .02))));
    const sn = s => { const t = stan(s); return [-t[1], t[0]]; };
    // shrug: the shoulders rise .17 T per unit up to .4, then only .12 as fast (the neck sinks instead). Above that
    // the joints used to climb past the chin and the sleeves stood up in tall arches beside the head (rig v2 fix).
    const shrA = p.shrug || 0, shr = (shrA > .4 ? .4 + (shrA - .4) * .12 : shrA) * .17 * T;
    const sa = rot(fwT, (p.tilt || 0) * D2R), pa = rot(fw, (p.ptilt || 0) * D2R);
    // v2 tuck (0-1): the shoulders settle into the top (joints in and a little down), so hanging arms sit against it
    const tk = p.tuck || 0;
    const sk = ch.shW * (1 - .78 * turn) * (1 - .24 * tk), hk = ch.hipW * (1 - .7 * turn);
    const shC = add(spine(.92), mul(upT, shr - tk * .035 * T));
    let shB = sub(shC, mul(sa, sk)), shF = add(shC, mul(sa, sk * .92));
    // v2 shoulders: aX.up raises (+) or drops (-) that shoulder alone (in shrug units); aX.lead pushes it toward the
    // hand (in shoulder half-widths), so the shoulder leads a reach. The torso draws a shoulder mass to follow it.
    const shoulder = (shp, q) => {
      if (!q || (!q.lead && !q.up)) return shp;
      let s2 = shp;
      if (q.up) s2 = add(s2, mul(upT, q.up * .17 * T));
      if (q.lead && q.h) s2 = add(s2, mul(norm(q.h), q.lead * ch.shW));
      return s2;
    };
    const shB0 = shB, shF0 = shF;
    shB = shoulder(shB, p.aB); shF = shoulder(shF, p.aF);
    const hipB = sub(root, mul(pa, hk)), hipF = add(root, mul(pa, hk * .95));
    const hd = p.head || {};
    const neckBase = add(spine(.98), mul(upT, shr * .3));
    const hT = (hd.tilt || 0) * D2R;
    const nAng = lt + hT * .45;
    const nDir = [Math.sin(nAng), -Math.cos(nAng)];
    const neckLen = ch.neck * (hd.nl == null ? 1 : hd.nl) * (1 - clamp(p.shrug || 0, 0, 1) * .5);
    const headBase = add(add(neckBase, mul(nDir, neckLen)), [(hd.dx || 0) * ch.head, (hd.dy || 0) * ch.head]);
    const headAng = lt + hT;
    const hp = (x, y) => add(headBase, rot([x * ch.head, y * ch.head], headAng));   // a point on the (profile) head
    const leg = (q, hip) => {
      q = q || {}; const f = q.f || [0, 0];
      let ank = [f[0] * L, f[1] * L - ch.ankle], knee;
      if (q.k) knee = [q.k[0] * L, q.k[1] * L - ch.ankle];
      else if (p.seat && dist(hip, ank) > L * .985) {
        // the seat is too high to reach the floor: thigh rests forward, the shin dangles
        const sx = Math.sign(ank[0] - hip[0]) || 1;
        knee = add(hip, [sx * L * .49, L * .08]);
        ank = add(knee, [sx * L * (.08 + (q.sw || 0)), L * .49]);
      } else knee = ik(hip, ank, L * .5, L * .5, q.b == null ? 1 : q.b);
      if (p.seat && kD !== 1) { const fs = v => [hip[0] + (v[0] - hip[0]) * kD, v[1]]; knee = fs(knee); ank = fs(ank); }
      return { hip, knee, ank, a: (q.a || 0) * D2R, q };
    };
    const hasT = env.tableH != null;
    const fslArm = q => !!(env.fsl && q && q.z === 'back' && !q.at && !q.ft && !q.tb && !q.k && !q.tk && !q.fl && !env['reach' + (q === p.aF ? 'F' : 'B')] && (q.h || [0, .95])[1] >= .55);
    const kD = env.depth || 1;   // < 1: the table runs toward camera, so reach and thighs foreshorten in x
    const tbl = v => [env.tableX + v[0] * A * kD, -env.tableH + v[1] * A];
    const carryAt = () => add(shB, [0, -ch.armW.up * .62]);   // Ep01: the far shoulder's top (the column's contact)
    // Ep01 §12: aX.kn 'F' | 'B' = that knee + aX.ko (hand sizes; default [0, -.5], above it); never past the arm's reach
    const kneeAt = (q, H, sh, A) => { const ko = q.ko || [0, -.5], w = add(LG[q.kn].knee, [ko[0] * H, ko[1] * H]), v = sub(w, sh), dv = len(v); return dv > A * .995 ? add(sh, mul(v, A * .995 / dv)) : w; };
    const arm = (q, sh, side) => {
      q = q || {};
      // v2 aX.st: the arm stretches (0.15-0.25 = a reach that grows 15-25%): bones and the hand target both lengthen
      const A = q.st ? S_A * (1 + q.st) : S_A;
      const H = ch.hand, fk = q.s === 'fork' || q.s === 'forkP';
      const fa = (q.fa == null ? 70 : q.fa) * D2R, fdir = [Math.cos(fa), Math.sin(fa)];
      const reach = env['reach' + side];
      let wr;
      if (reach) wr = fk ? sub(reach, mul(fdir, H * FORK.tip)) : reach.slice();
      else if (q.at === 'aim') {   // Ep01 §7+: opts.aimF / aimB (canvas) + ao (hand sizes), else h; never past the arm's reach
        const am0 = env['aim' + side], ao = q.ao || [0, 0];
        const ap = am0 || q.ap;   // (q.ap is already in env.aim via figure(); kept for skeleton() called on its own)
        if (ap) { wr = add(ap, [ao[0] * H, ao[1] * H]); const v = sub(wr, sh), dv = len(v); if (dv > A * .995) wr = add(sh, mul(v, A * .995 / dv)); }
        else if (q.kn && LG) wr = kneeAt(q, H, sh, A);
        else { const h = q.h || [0, .95]; wr = add(sh, [h[0] * A, h[1] * A]); }
      }
      else if (q.at === 'mouth') wr = fk ? sub(hp(.32, -.18), mul(fdir, H * FORK.tip * .96)) : add(hp(.34, -.10), [H * .1, H * .5]);
      else if (q.at === 'chin') { const ao = q.ao || [-.05, .6]; wr = add(hp(.16, .04), [ao[0] * H, ao[1] * H]); }
      else if (q.at === 'hat') { const ao = q.ao || [.05, .25]; wr = add(hp(.62, -.74), rot([ao[0] * H, ao[1] * H], headAng)); }   // fingers on the brim
      else if (q.at === 'carry') {   // Ep01 §7: a hand on the column drum lying on the far shoulder (POPW.columnCarry, origin = carryAt)
        const ck = env.carryK || 1, c0 = carryAt(), co = q.co || (side === 'F' ? [70, -6] : [-48, -60]), wo = q.wo || (side === 'F' ? [-.32, .12] : [0, .32]);
        wr = add(c0, [co[0] * ck + wo[0] * H, co[1] * ck + wo[1] * H]); }
      else if (q.ft && LG) { const fo = q.fo || [0, -.5]; wr = add(LG[q.ft].ank, [fo[0] * H, fo[1] * H]); }                // at a shoe (lacing)
      else if (q.kn && LG) wr = kneeAt(q, H, sh, A);   // Ep01 §12: at a knee (a card on the knee, a hand in the lap)
      else if (q.tb && hasT) wr = fk ? sub(tbl(q.tb), mul(fdir, H * FORK.tip)) : tbl(q.tb);   // a fork's tb is where its TIP goes
      else { const h = q.h || [0, .95]; wr = add(sh, [h[0] * A, h[1] * A]); }
      let el;
      if (q.k) el = add(sh, [q.k[0] * A, q.k[1] * A]);
      else if (q.tk && hasT) el = tbl(q.tk);
      else if (q.fl && hasT) {
        const e = [wr[0] - A * .46 * kD, -env.tableH - A * .03];
        el = dist(sh, e) < A * .6 ? e : ik(sh, wr, A * .5, A * .5, q.b == null ? 1 : q.b);
      } else el = ik(sh, wr, A * .5, A * .5, q.b == null ? -1 : q.b);
      if (fslArm(q)) {   // a front-facing Sam's hanging arm behind the body: the elbow at the side of the vest, never inside it
        const out = side === 'F' ? 1 : -1;
        sh = add(sh, mul(sa, out * .03 * A));   // the shoulder joint out to the vest's edge (a front view has square shoulders)
        const ex = sh[0] + out * ((wr[0] - sh[0]) * out < -.05 * A ? .11 : .035) * A;   // hands behind: elbows out
        el = [out > 0 ? Math.max(el[0], ex) : Math.min(el[0], ex), Math.max(sh[1] + .40 * A, Math.min(el[1], sh[1] + .50 * A))];
        if (q.rr == null) q = Object.assign({}, q, { rr: .4 });   // a crisper elbow, so the bend reads at the vest's edge
      }
      return { sh, el, wr, q, fdir };
    };
    const LB = leg(p.lB, hipB), LF = leg(p.lF || { f: [.1, 0] }, hipF), LG = { B: LB, F: LF };
    const out = { L, A, T, turn, lean, up, fw, root, chest, spine, sn, shB, shF, hipB, hipF, neckBase, headBase, headAng, hp,
      lB: LB, lF: LF, aB: arm(p.aB, shB, 'B'), aF: arm(p.aF, shF, 'F'), p, env };
    if (env.fsl) out.fsl = { B: fslArm(p.aB), F: fslArm(p.aF) };
    if (p.carry) out.carry = carryAt();
    // v2: where the shoulders sat before lead/up; a shoulder that only drops sinks into the torso and needs no mass
    const massFrom = (s0, s1, q) => (q && (q.lead || q.up > 0)) ? s0 : s1;
    if (shB !== shB0 || shF !== shF0) out.sh0 = { B: massFrom(shB0, shB, p.aB), F: massFrom(shF0, shF, p.aF) };
    return out;
  }

  // ------------------------------------------------------------------ width profiles
  const legWF = ch => { const w = ch.legW; return wkeys([[0, w.thigh], [.2, w.thigh * .96], [.44, w.knee * 1.12], [.52, w.knee], [.66, w.calf], [.9, w.ankle * 1.05], [1, w.ankle]]); };
  const armWF = ch => { const w = ch.armW; return w.bicep ? wkeys([[0, w.up * .92], [.22, w.up * 1.08], [.46, w.el], [.66, w.fo * 1.05], [1, w.wr]]) : wkeys([[0, w.up], [.25, w.up * .97], [.5, w.el], [.68, w.fo], [1, w.wr]]); };

  // ------------------------------------------------------------------ torso outline from rows [s, halfwidth, corner?, frontExtra]
  function torsoPts(S, rows, ch) {
    const kF = 1 - .2 * S.turn, kB = 1 - .38 * S.turn;
    const F = [], B = [];
    for (const r of rows) {
      const c = S.spine(r[0]), n = S.sn(r[0]);
      const fe = (r[3] || 0);
      F.push([c[0] + n[0] * (r[1] * kF + fe), c[1] + n[1] * (r[1] * kF + fe), r[2]]);
      B.push([c[0] - n[0] * (r[1] * kB + (r[4] || 0)), c[1] - n[1] * (r[1] * kB + (r[4] || 0)), r[2]]);
    }
    return F.concat(B.reverse());
  }
  const atS = (S, s, w) => add(S.spine(s), mul(S.sn(s), w));

  // ------------------------------------------------------------------ hands
  // fingers: [index, middle, ring, pinky], each a chain of [angle deg (+ = toward palm side), length in H]
  const CURL = [[[8, .13], [96, .11]], [[10, .14], [98, .11]], [[12, .13], [100, .1]], [[14, .11], [102, .09]]];
  const GEST = {
    open: { f: [[[-30, .25], [-26, .17]], [[-10, .27], [-6, .19]], [[9, .25], [13, .17]], [[27, .2], [31, .13]]], t: [[-66, .2], [-86, .16]], tu: 1 },
    wave: { f: [[[-16, .25], [-14, .18]], [[-5, .27], [-3, .19]], [[6, .25], [8, .17]], [[17, .2], [19, .13]]], t: [[-58, .2], [-80, .15]], tu: 1 },
    palm: { f: [[[-20, .25], [-8, .16]], [[-6, .27], [4, .17]], [[8, .25], [18, .16]], [[22, .2], [30, .12]]], t: [[-60, .2], [-76, .15]], tu: 1 },
    relax: { f: [[[-8, .23], [26, .17]], [[-1, .26], [32, .17]], [[6, .24], [40, .15]], [[13, .19], [48, .12]]], t: [[-42, .19], [-16, .15]], tu: 1 },
    point: { ball: 1, f: [[[-6, .28], [-4, .22]]], t: [[18, .2]], sep: 2 },
    fist: { ball: 1, f: [], t: [[22, .26]], sep: 3 },
    grip: { ball: 1, f: [], t: [[30, .24]], sep: 3 },
    peace: { ball: 1, f: [[[-22, .27], [-20, .2]], [[0, .28], [2, .2]]], t: [[24, .22]], sep: 1 },
    thumb: { ball: 1, f: [], t: [[-84, .2], [-92, .14]], sep: 3 },
    phone: { f: [], t: [], phone: 1 },
    // rev 2: the guard's salute: a flat blade, fingers straight and together, the thumb laid along the side
    salute: { f: [[[-5, .26], [-4, .19]], [[-2, .28], [-1, .2]], [[1, .26], [2, .18]], [[4, .21], [5, .14]]], t: [[-28, .17], [-8, .13]], tu: 1 }
  };
  const FB = [[.43, -.125], [.47, -.042], [.46, .042], [.42, .124]];
  function fingerChain(base, segs, r, H) {
    const caps = []; let p = base;
    for (let i = 0; i < segs.length; i++) {
      const ang = segs[i][0] * D2R, l = segs[i][1] * H;
      const q = add(p, [Math.cos(ang) * l, Math.sin(ang) * l]);
      caps.push(capsule(p, q, r * (i ? .94 : 1), r * (i ? .9 : .97)));
      p = q;
    }
    return { caps, tip: p };
  }
  // draw a hand at wrist w, pointing along angle ang (radians). Local: +x out, thumb toward -y.
  function drawHand(P, g, skinCol, H, w, ang, shape, opt) {
    opt = opt || {};
    if (shape === 'pocket' || shape === 'none') return;
    const G = GEST[shape] || GEST.relax;
    g.save(); g.translate(w[0], w[1]); g.rotate(ang); if (opt.flip) g.scale(1, -1);
    const r = .07 * H, pk = (G.palm || 1);
    const palm = blob(S_([[-.05, -.12], [.14, -.17], [.40 * pk, -.17], [.48 * pk, -.07], [.47 * pk, .1], [.40 * pk, .17], [.14, .17], [-.05, .12]], H));
    if (G.phone) {
      // palm behind the phone, fingertips over the far edge, thumb on the screen
      const tt = opt.tt || 0;
      P.shape([palm], skinCol, 1);
      const ph = new Path2D(); const pw = .40 * H, plh = .78 * H;
      g.save(); g.translate(.42 * H, -.02 * H); g.rotate(-.18);
      const rr = .07 * H; ph.roundRect ? ph.roundRect(-plh / 2, -pw / 2, plh, pw, rr) : ph.rect(-plh / 2, -pw / 2, plh, pw);
      P.shape([ph], INK, 0);
      P.line(seg([-plh * .3, -pw * .28], [plh * .2, -pw * .28]), 1, opt.glint || PAL.lilac);
      const tips = [];
      for (let i = 0; i < 3; i++) tips.push(capsule([-plh * .12 + i * plh * .17, pw * .42], [-plh * .12 + i * plh * .17 + .02 * H, pw * .62], r * .9, r * .85));
      P.shape(tips, skinCol, 1);
      const th = capsule([-plh * .42, -pw * .55], [-plh * .05 + tt * plh * .22, -pw * .05 - tt * pw * .1], r * 1.05, r * .95);
      P.shape([th], skinCol, 1);
      g.restore();
      g.restore(); return;
    }
    const fingers = [];
    if (G.ball) {
      // a cartoon fist: one rounded knuckle block, any extended fingers, thumb laid over the top
      const ball = blob(S_([[-.05, -.12], [.14, -.17], [.44, -.18], [.58, -.10], [.60, .06], [.53, .18], [.14, .17], [-.05, .12]], H));
      G.f.forEach((segs, i) => { const fc = fingerChain([.48 * H, (-.10 + i * .085) * H], segs, r, H); fingers.push(...fc.caps); });
      P.shape([ball].concat(fingers), skinCol, 1);
      for (let i = 0; i < G.sep; i++) { const y = (.12 - i * .085) * H; P.line(curve([[.60 * H, y - .01 * H], [.50 * H, y + .005 * H]]), .85); }
      const th = fingerChain([.14 * H, -.15 * H], G.t, r * 1.12, H);
      P.shape(th.caps, skinCol, 1);
      g.restore(); return;
    }
    if (opt.splay || opt.fl) {
      // v2: fingers extend (fl) and splay (splay) past the model, for a longing reach or a startled hand
      const sp = opt.splay || 1, fl = opt.fl || 1;
      G.f.forEach((segs, i) => { const fc = fingerChain([FB[i][0] * H * pk, FB[i][1] * H * (1 + (sp - 1) * .35)], segs.map(q => [q[0] * sp, q[1] * fl]), r, H); fingers.push(...fc.caps); });
      const th2 = fingerChain([.1 * H, -.15 * H], G.t.map(q => [q[0] * (1 + (sp - 1) * .35), q[1] * (1 + (fl - 1) * .6)]), r * 1.1, H);
      if (G.tu) P.shape([palm].concat(th2.caps, fingers), skinCol, 1);
      else { P.shape([palm].concat(fingers), skinCol, 1); P.shape(th2.caps, skinCol, 1); }
      g.restore(); return;
    }
    G.f.forEach((segs, i) => { const fc = fingerChain([FB[i][0] * H * pk, FB[i][1] * H], segs, r, H); fingers.push(...fc.caps); });
    const th = fingerChain([.1 * H, -.15 * H], G.t, r * 1.1, H);
    if (G.tu) P.shape([palm].concat(th.caps, fingers), skinCol, 1);
    else { P.shape([palm].concat(fingers), skinCol, 1); P.shape(th.caps, skinCol, 1); }
    // knuckle creases between curled fingers
    if (G.sep) for (let i = 4 - G.sep; i < 3; i++) {
      const y = (FB[i][1] + FB[i + 1][1]) / 2 * H, x = .5 * H * pk + .1 * H;
      P.line(curve([[x - .02 * H, y], [x + .05 * H, y + .01 * H]]), .8);
    }
    g.restore();
  }

  // ------------------------------------------------------------------ shoes (local: ankle at origin, +x toe, ground at y = G)
  function drawShoe(P, g, ch, ank, a, opt) {
    const sh = ch.shoes || { type: 'trainer', color: '#fff' }, Sz = ch.shoe * (sh.big ? 1.08 : 1), G = ch.ankle;
    g.save(); g.translate(ank[0], ank[1]); g.rotate(a || 0);
    const k = Sz;
    if (opt && opt.hero && sh.type === 'lace' && !sh.half && (sh.color === 'shoe' || sh.worn) && W.POPW && W.POPW.shoe) {   // Ep01 §18: the hero shoe
      const r = P.skip || P.on || P.deferring || P.tint ? null : drawHeroShoe(P, g, sh, k, G, opt);
      if (r !== null) { g.restore(); const out = {}; for (const n in r) out[n] = add(ank, rot([r[n].x, r[n].y], a || 0)); return out; }
    }
    if (sh.type === 'sock') drawSock(P, g, sh, k, G, opt && opt.shin ? rot(opt.shin, -(a || 0)) : null, opt && opt.wa);
    else if (sh.type === 'lace' && sh.half) {
      // v2 'half': the toe is in, the heel is not. The shoe sits .12 shoe forward with its heel counter trodden flat,
      // and the sock heel stands on the counter and bulges out behind it (past the trouser hem, so it reads)
      const sk = (ch.shoeStates && ch.shoeStates.socks) || { color: '#cfc8bc', shade: '#b4ac9f' }, cb = G - .155 * k;
      g.save(); g.translate(.12 * k, 0); drawLace(P, g, Object.assign({}, sh, { crushed: 1 }), k, G); g.restore();
      P.shape([blob([[.03 * k, cb + .005 * k, 1], [-.15 * k, cb + .012 * k], [-.27 * k, cb - .005 * k], [-.33 * k, cb - .07 * k], [-.30 * k, cb - .15 * k], [-.18 * k, cb - .20 * k], [.0, cb - .17 * k]])], sk.color, 1);
      P.line(curve([[-.29 * k, cb - .01 * k], [-.18 * k, cb + .004 * k], [-.06 * k, cb + .002 * k]]), .8, sk.shade);
      P.line(curve([[-.23 * k, cb - .15 * k], [-.18 * k, cb - .08 * k], [-.21 * k, cb - .02 * k]]), .7);
    } else if (sh.type === 'lace') drawLace(P, g, sh, k, G);
    else if (sh.type === 'heel') {
      // foot (skin) + black pump + spike heel; G is the heel height
      const foot = blob([[-.10 * k, -.08 * k], [.10 * k, -.02 * k], [.46 * k, G - .14 * k], [.70 * k, G - .03 * k, 1], [.40 * k, G], [.0 * k, .30 * G], [-.12 * k, .1 * k]]);
      P.shape([foot], ch.skin, 0);
      const pump = blob([[-.16 * k, .02 * k], [.02 * k, .30 * G], [.36 * k, G - .02 * k], [.74 * k, G, 1], [.56 * k, G - .14 * k], [.30 * k, G - .22 * k], [.06 * k, .02 * k], [-.10 * k, -.06 * k]]);
      const spike = poly([[-.16 * k, .0], [-.06 * k, .1 * k], [-.10 * k, G], [-.14 * k, G]], true);
      P.ink([pump, spike]);
      P.hl(curve([[.30 * k, G - .14 * k], [.48 * k, G - .09 * k]]), 1);
    } else if (sh.type === 'sandal') {
      const sock = blob([[-.24 * k, G - .30 * k], [-.18 * k, -.18 * k], [.06 * k, -.14 * k], [.34 * k, G - .30 * k], [.66 * k, G - .18 * k], [.70 * k, G - .06 * k], [-.24 * k, G - .06 * k]]);
      P.shape([sock], sh.sock || '#fff', 1);
      const sole = blob([[-.28 * k, G - .08 * k], [.72 * k, G - .08 * k], [.76 * k, G, 1], [-.28 * k, G, 1]]);
      P.ink([sole]);
      P.line(curve([[.18 * k, G - .34 * k], [.30 * k, G - .14 * k], [.36 * k, G - .06 * k]]), 2.6);
      P.line(curve([[-.12 * k, G - .30 * k], [-.06 * k, G - .14 * k], [-.04 * k, G - .06 * k]]), 2.6);
    } else if (sh.type === 'loafer') {
      const sT = .07 * k, gy = G - sT, col = -.05 * k, lc = '#ffffff';
      const up = blob([[-.27 * k, gy + 1, 1], [-.30 * k, (gy + col) * .5], [-.22 * k, col], [.04 * k, col + .06 * k], [.20 * k, gy - .21 * k], [.50 * k, gy - .21 * k], [.70 * k, gy - .11 * k], [.76 * k, gy + 1, 1]]);
      const sole = blob([[-.29 * k, gy, 1], [.66 * k, gy, 1], [.78 * k, gy - .02 * k], [.78 * k, G - .02 * k], [.70 * k, G, 1], [-.28 * k, G, 1]]);
      P.shape([up, sole], sh.color, 1);
      P.line(seg([-.27 * k, gy + .012 * k], [.72 * k, gy + .012 * k]), .8, lc);
      P.line(curve([[.08 * k, col + .1 * k], [.24 * k, gy - .17 * k], [.42 * k, gy - .17 * k]]), .9, lc);
      P.line(curve([[.20 * k, gy - .12 * k], [.30 * k, gy - .15 * k], [.40 * k, gy - .12 * k]]), .9, lc);
      P.hl(curve([[.50 * k, gy - .16 * k], [.64 * k, gy - .10 * k]]), 1.4);
    } else if (sh.type === 'slipper') {
      const gy = G - .06 * k;
      const up = blob([[-.26 * k, gy + 1, 1], [-.28 * k, gy - .14 * k], [-.10 * k, gy - .20 * k], [.30 * k, gy - .26 * k], [.60 * k, gy - .19 * k], [.75 * k, gy - .04 * k], [.75 * k, gy + 1, 1]]);
      const sole = blob([[-.28 * k, gy, 1], [.77 * k, gy, 1], [.77 * k, G, 1], [-.28 * k, G, 1]]);
      P.shape([up], sh.color, 1);
      P.shape([sole], sh.sole || PAL.cream, 1);
      const fl = []; for (let i = 0; i < 5; i++) { const t = i / 4; fl.push(circ(lerp(.0, .44, t) * k, lerp(gy - .20 * k, gy - .27 * k, Math.sin(t * Math.PI)), .075 * k)); }
      P.shape(fl, sh.fluff || '#ffffff', .6);
    } else if (sh.type === 'slide') {
      const gy = G - .1 * k;
      const sock = blob([[-.24 * k, gy + .02 * k], [-.24 * k, -.18 * k], [.04 * k, -.16 * k], [.30 * k, gy - .22 * k], [.62 * k, gy - .14 * k], [.70 * k, gy + .02 * k]]);
      P.shape([sock], sh.sock || '#ffffff', 1);
      P.ink([blob([[-.30 * k, gy, 1], [.70 * k, gy, 1], [.78 * k, gy + .04 * k], [.74 * k, G, 1], [-.30 * k, G, 1]])], sh.sole || INK);
      P.shape([blob([[.06 * k, gy + .01 * k, 1], [.10 * k, gy - .24 * k], [.32 * k, gy - .31 * k], [.56 * k, gy - .22 * k], [.60 * k, gy + .01 * k, 1]])], sh.color, 1);
      P.line(curve([[.16 * k, gy - .17 * k], [.32 * k, gy - .23 * k], [.48 * k, gy - .16 * k]]), 1.8, sh.stripe || '#ffffff');
    } else {
      const chunky = sh.type === 'chunky', hi = sh.type === 'hightop';
      const sT = (chunky ? .16 : .085) * k, gy = G - sT;         // top of the sole
      const col = hi ? -.42 * k : -.13 * k;                      // collar height (ankle = 0)
      const up = blob([[-.26 * k, gy + 1, 1], [-.30 * k, (gy + col) * .5], [-.24 * k, col], [-.06 * k, col + .05 * k], [.06 * k, col - .02 * k],
        [.14 * k, col + .06 * k], [.30 * k, gy - .21 * k], [.52 * k, gy - .19 * k], [.68 * k, gy - .11 * k], [.72 * k, gy + 1, 1]]);
      const sole = blob([[-.29 * k, gy, 1], [.62 * k, gy, 1], [.76 * k, gy - .03 * k], [.78 * k, G - .03 * k], [.70 * k, G, 1], [-.28 * k, G, 1]]);
      P.shape([up], sh.color, 1);
      P.shape([sole], sh.sole || '#fff', 1);
      // laces, toe cap, side stripe
      const l0 = [.11 * k, col + .1 * k], l1 = [.30 * k, gy - .19 * k];
      for (let i = 0; i < 3; i++) { const c = lerp2(l0, l1, .1 + i * .36); P.line(seg(add(c, [-.045 * k, -.02 * k]), add(c, [.03 * k, .05 * k])), .9); }
      P.line(curve([[.46 * k, gy], [.50 * k, gy - .12 * k], [.62 * k, gy - .14 * k]]), .9);
      if (sh.stripe) P.line(curve([[-.20 * k, gy - .03 * k], [.0 * k, gy - .13 * k], [.24 * k, gy - .03 * k]]), 2.6, sh.stripe);
      if (hi) { P.line(curve([[-.27 * k, col + .26 * k], [-.10 * k, col + .22 * k], [.08 * k, col + .26 * k]]), .9); P.dot(-.17 * k, col + .14 * k, .022 * k, '#fff'); }
      if (chunky) P.line(curve([[-.26 * k, G - .08 * k], [.3 * k, G - .085 * k], [.74 * k, G - .08 * k]]), .9);
    }
    g.restore();
  }

  // Ep01 §18 hero shoes: World's POPW.shoe side view on the foot (opts.shoeLaces / heroShoes), the same pair as World's
  // display pair (E9), at World's size (POPP Sam at scale S wears s = S x EP01.SAM_SHOE = 1.07 per unit of scale), its
  // ground on POPP's ground line, heel and toe centred on POPP's own shoe. Lace states: 'tied' (the bow) | 'loop' (one
  // bunny ear, the other end loose) | 'loose' (both ends down the sides and on the floor) | 'held' (no ends: the page
  // draws them from info.shoeX.knot to the hands). Yellow, scuffed (leg F) and battered all go through it.
  const HERO = { s: 1.07, x: .2175, hem: .34 };   // s per (ch.shoe / 122); the shoe's ground point x (shoe units); the seated hem lift
  function drawHeroShoe(P, g, sh, k, G, opt) {
    const st = opt.hero === true ? 'tied' : opt.hero, o = { view: 'side', lw: P.lw, laces: st === 'held' ? 'tied' : st };
    if (st === 'held') o.bow = false;
    if (sh.worn) o.battered = true;
    if (sh.scuff) { o.scuff = sh.scuff === 'smudge' ? 'smudge' : true; if (opt.t != null) o.t = opt.t; else o.scuffFrame = 0; }   // v2.1: 'smudge' passes through to World
    return W.POPW.shoe(g, HERO.x * k, G, HERO.s * k / 122, o);
  }

  // ------------------------------------------------------------------ head (local: base of skull at origin, +x face, units of head height)
  const NOSE = {
    long: [[.36, -.60], [.62, -.36], [.56, -.30], [.36, -.30]],
    pointy: [[.36, -.58], [.58, -.40], [.60, -.33, 1], [.38, -.31]],
    button: [[.36, -.52], [.50, -.44], [.50, -.34], [.38, -.32]],
    bulb: [[.36, -.60], [.52, -.48], [.62, -.38], [.56, -.28], [.38, -.30]],
    big: [[.34, -.64], [.58, -.44], [.68, -.30], [.58, -.24], [.40, -.27]],
    sam: [[.36, -.62], [.50, -.46], [.57, -.36], [.55, -.30], [.47, -.28], [.37, -.30]],
    beak: [[.34, -.68], [.56, -.52], [.71, -.36], [.67, -.27], [.54, -.26], [.38, -.30]]
  };
  function headShape(ch) {
    const s = [[-.20, .02], [-.42, -.28], [-.44, -.62], [-.28, -.92], [.02, -1.02], [.28, -.92], [.38, -.72], [.40, -.56], [.39, -.32], [.38, -.16], [.30, -.03], [.08, .05]];
    if (ch.id === 'mo') return s.map(p => [p[0] * 1.06, p[1] * (p[1] < -.6 ? 1.02 : 1)]);
    if (ch.id === 'rosa') return s.map(p => [p[0] * 1.08, p[1] * (p[1] > -.2 ? .94 : 1)]);
    if (ch.id === 'bo') return s.map(p => [p[0] * .94, p[1] * 1.05]);
    if (ch.headK) return s.map(p => [p[0] * ch.headK[0], p[1] * (p[1] > -.2 ? ch.headK[2] || ch.headK[1] : ch.headK[1])]);
    return s;
  }
  // eyes: 'dot' 'wide' 'arc' 'lid' 'half' 'squint' 'shut' ('line'); sx mirrors for the left eye of a front face
  const EYE = { happy: 'arc', grin: 'arc', squint: 'squint', smug: 'lid', bored: 'lid', blank: 'dot', meh: 'lid', cool: 'dot', wink: 'arc', focus: 'squint',
    sleepy: 'half', chew: 'arc', chew2: 'shut', mm: 'lid', ask: 'wide', o: 'wide', shout: 'squint',
    // Brain Dose Ep01 expressions (Sam, the guard, Future Sam)
    longing: 'soft', guilty: 'side', polite: 'arc', hopeful: 'bright', calm: 'calm', serene: 'closed', deadpan: 'flat',
    proud: 'closed', fussy: 'flat', wistful: 'flat', notice: 'wide', disgust: 'flat',
    // Ep01 full production (§12 wedged): strain / strainb (the eye darts forward / back), wince (one eye screwed shut)
    strain: 'fwd', strainb: 'bk', wince: 'squint',
    deadpanb: 'flatb' };   // Ep01 §14: deadpan, the eye slid to the back corner (a three-quarter head looking at camera)
  // brows for the Ep01 expressions: [outer, middle, inner] lift in head heights (negative = up)
  const XBROW = Object.assign(Object.create(null), { longing: [.01, -.03, -.10], guilty: [.02, -.01, -.08], polite: [-.05, -.07, -.05], hopeful: [-.09, -.11, -.09],
    calm: [.01, .0, .01], serene: [-.03, -.04, -.02], deadpan: [.03, .03, .03], proud: [-.03, -.05, -.02], fussy: [-.01, .02, .06],
    wistful: [.02, .0, -.04], notice: [-.06, -.09, -.06], disgust: [-.03, .03, .08], strain: [.03, -.02, -.10], strainb: [.03, -.02, -.10], wince: [.04, .05, .09], deadpanb: [.03, .03, .03] });
  function drawEye(P, x, y, h, E, sx) {
    sx = sx || 1; const X_ = d => x + sx * d * h;
    if (E === 'dot') P.dot(x, y, .052 * h);
    else if (E === 'wide') P.dot(x, y, .064 * h);
    else if (E === 'arc') P.line(arcP(x, y + .03 * h, .07 * h, Math.PI * 1.1, Math.PI * 1.9), 1.1);
    else if (E === 'lid') { P.dot(X_(.01), y + .02 * h, .045 * h); P.line(seg([X_(-.08), y - .01 * h], [X_(.09), y - .01 * h]), 1.1); }
    else if (E === 'half') { P.dot(X_(.01), y + .035 * h, .04 * h); P.line(curve([[X_(-.08), y + .012 * h], [X_(0), y - .004 * h], [X_(.09), y + .016 * h]]), 1.25); }
    else if (E === 'squint') P.line(curve([[X_(-.07), y - .04 * h], [X_(.05), y], [X_(-.06), y + .04 * h]]), 1.1);
    // Ep01 eyes: soft (longing), side (looking away), bright (hopeful), calm, closed (serene), flat (deadpan)
    else if (E === 'soft') { P.dot(x, y + .01 * h, .058 * h); P.line(curve([[X_(-.09), y - .02 * h], [X_(0), y - .075 * h], [X_(.09), y - .04 * h]]), 1); }
    else if (E === 'side') { P.dot(X_(-.03), y + .025 * h, .047 * h); P.line(seg([X_(-.09), y - .03 * h], [X_(.08), y - .005 * h]), 1.15); }
    else if (E === 'bright') { P.dot(x, y, .066 * h); P.dot(X_(.022), y - .022 * h, .018 * h, '#ffffff'); }
    else if (E === 'calm') { lidDot(P, X_(.01), y + .02 * h, .05 * h, -.022 * h); P.line(curve([[X_(-.08), y + .0 * h], [X_(.01), y - .006 * h], [X_(.09), y + .002 * h]]), 1.1); }
    else if (E === 'closed') P.line(arcP(x, y - .03 * h, .07 * h, Math.PI * .15, Math.PI * .85), 1.15);
    else if (E === 'flat') { lidDot(P, X_(.01), y + .022 * h, .054 * h, -.004 * h); P.line(seg([X_(-.095), y + .018 * h], [X_(.095), y + .018 * h]), 1.6); }
    else if (E === 'flatb') { lidDot(P, X_(-.04), y + .022 * h, .054 * h, -.004 * h); P.line(seg([X_(-.095), y + .018 * h], [X_(.095), y + .018 * h]), 1.6); }
    else if (E === 'fwd' || E === 'bk') { const dx = E === 'fwd' ? .04 : -.045; P.dot(X_(dx), y + .008 * h, .05 * h); P.line(curve([[X_(-.09), y - .03 * h], [X_(0), y - .062 * h], [X_(.09), y - .05 * h]]), 1); }
    else P.line(seg([X_(-.07), y], [X_(.07), y + .01 * h]), 1.1);
  }
  // a pupil under a lid: the part of a disc below a chord d px from its centre (negative = above the centre)
  function lidDot(P, cx, cy, r, d) {
    const t = Math.asin(clamp(d / r, -1, 1)), p = new Path2D();
    p.moveTo(cx + Math.cos(t) * r, cy + Math.sin(t) * r); p.arc(cx, cy, r, t, Math.PI - t, false); p.closePath(); P.ink(p);
  }
  function browLift(expr) { return expr === 'meh' || expr === 'o' ? -.08 : expr === 'ask' ? -.12 : expr === 'focus' || expr === 'shout' ? .03 : expr === 'sleepy' ? .03 : 0; }
  // Ep01 mouths, profile (pr) and front (fr); everything else falls through to the round-1 mouths
  const DARK = '#5b1020';
  const XMOUTH = Object.assign(Object.create(null), {
    longing: { pr: (P, h, H) => P.shape([ell(.30 * h, -.165 * h, .03 * h, .038 * h, 0)], DARK, 1), fr: (P, h, H) => P.shape([ell(0, -.17 * h, .034 * h, .042 * h, 0)], DARK, 1) },
    guilty: { pr: (P, h, H) => P.line(curve(H([[.21, -.165], [.25, -.182], [.29, -.162], [.33, -.18], [.36, -.168]])), 1.1),
      fr: (P, h, H) => P.line(curve(H([[-.09, -.175], [-.045, -.19], [0, -.172], [.045, -.188], [.09, -.176]])), 1.1) },
    polite: { pr: (P, h, H) => { P.line(curve(H([[.21, -.20], [.29, -.16], [.36, -.195]])), 1.1); P.line(seg(H([[.20, -.208]])[0], H([[.215, -.186]])[0]), .9); },
      fr: (P, h, H) => { P.line(curve(H([[-.10, -.20], [0, -.16], [.10, -.20]])), 1.1); for (const sx of [-1, 1]) P.line(seg(H([[sx * .105, -.21]])[0], H([[sx * .095, -.188]])[0]), .9); } },
    hopeful: { pr: (P, h, H) => P.shape([blob(H([[.22, -.192], [.36, -.198, 1], [.31, -.152], [.26, -.156]]))], DARK, 1),
      fr: (P, h, H) => P.shape([blob(H([[-.09, -.195, 1], [.09, -.195, 1], [.05, -.15], [-.05, -.15]]))], DARK, 1) },
    calm: { pr: (P, h, H) => P.line(curve(H([[.23, -.178], [.29, -.165], [.35, -.184]])), 1.05), fr: (P, h, H) => P.line(curve(H([[-.075, -.186], [0, -.168], [.075, -.186]])), 1.05) },
    serene: { pr: (P, h, H) => P.line(curve(H([[.22, -.186], [.29, -.161], [.36, -.19]])), 1.05), fr: (P, h, H) => P.line(curve(H([[-.085, -.19], [0, -.164], [.085, -.19]])), 1.05) },
    proud: { pr: (P, h, H) => P.line(curve(H([[.21, -.16], [.28, -.177], [.36, -.165]])), 1.2), fr: (P, h, H) => P.line(curve(H([[-.09, -.165], [0, -.18], [.09, -.165]])), 1.2) },
    fussy: { pr: (P, h, H) => { P.line(seg(H([[.22, -.17]])[0], H([[.28, -.172]])[0]), 1); P.line(circ(.31 * h, -.172 * h, .022 * h), 1); },
      fr: (P, h, H) => P.line(circ(0, -.176 * h, .026 * h), 1.1) },
    wistful: { pr: (P, h, H) => P.line(curve(H([[.22, -.168], [.30, -.173], [.35, -.164]])), 1.05), fr: (P, h, H) => P.line(curve(H([[-.08, -.17], [0, -.176], [.08, -.168]])), 1.05) },
    notice: { pr: (P, h, H) => P.shape([ell(.30 * h, -.17 * h, .032 * h, .042 * h, 0)], DARK, 1), fr: (P, h, H) => P.shape([ell(0, -.18 * h, .036 * h, .046 * h, 0)], DARK, 1) },
    // rev 2: disgust (Sam's "Absolutely not."): a sneer, the mouth pulled down and back with the lip curled, a cheek crease
    wince: { pr: (P, h, H) => P.line(curve(H([[.21, -.172], [.26, -.184], [.31, -.168], [.36, -.178]])), 1.15),
      fr: (P, h, H) => P.line(curve(H([[-.10, -.17], [-.03, -.186], [.04, -.168], [.10, -.18]])), 1.15) },
    disgust: { pr: (P, h, H) => { P.line(curve(H([[.20, -.15], [.25, -.168], [.31, -.176], [.35, -.168], [.37, -.18]])), 1.25); P.line(curve(H([[.27, -.235], [.29, -.22], [.30, -.205]])), .9); },
      fr: (P, h, H) => { P.line(curve(H([[-.10, -.16], [-.04, -.182], [.03, -.176], [.08, -.186], [.11, -.172]])), 1.25); P.line(curve(H([[.10, -.235], [.12, -.215]])), .9); } }
  });
  XMOUTH.strain = XMOUTH.strainb = XMOUTH.guilty;   // Ep01 §12: the tight wavy mouth
  function mouthProfile(P, h, expr) {
    const H = pts => S_(pts, h);
    if (XMOUTH[expr]) return XMOUTH[expr].pr(P, h, H);
    if (expr === 'grin') P.shape([blob(H([[.16, -.24], [.38, -.25], [.34, -.12], [.22, -.10]]))], '#ffffff', 1);
    else if (expr === 'shout' || expr === 'o' || expr === 'ask') {
      const mp = expr === 'shout' ? blob(H([[.18, -.25], [.38, -.26], [.36, -.08], [.24, -.06]])) : ell(.30 * h, -.17 * h, (expr === 'ask' ? .04 : .05) * h, (expr === 'ask' ? .05 : .065) * h, 0);
      P.shape([mp], '#5b1020', 1);
    } else if (expr === 'smile' || expr === 'happy' || expr === 'cool') P.line(curve(H([[.18, -.20], [.27, -.15], [.36, -.20]])), 1.1);
    else if (expr === 'smug') P.line(curve(H([[.20, -.17], [.30, -.16], [.37, -.21]])), 1.1);
    else if (expr === 'chew' || expr === 'chew2') { P.line(curve(H([[.21, -.18], [.26, -.15], [.31, -.19], [.36, -.16]])), 1.1); P.line(arcP(.13 * h, -.24 * h, .08 * h, -1.1, 1.1), .9); }
    else if (expr === 'mm') { P.line(curve(H([[.21, -.18], [.30, -.17], [.36, -.19]])), 1.4); P.line(seg(H([[.35, -.215]])[0], H([[.375, -.18]])[0]), .9); }
    else P.line(seg([.22 * h, -.17 * h], [.35 * h, -.18 * h]), 1.1);
  }
  function mouthFront(P, h, expr) {
    const H = pts => S_(pts, h);
    if (XMOUTH[expr]) return XMOUTH[expr].fr(P, h, H);
    if (expr === 'grin') P.shape([blob(H([[-.13, -.25, 1], [.13, -.25, 1], [.08, -.12], [-.08, -.12]]))], '#ffffff', 1);
    else if (expr === 'shout' || expr === 'o' || expr === 'ask') P.shape([expr === 'shout' ? blob(H([[-.12, -.26], [.12, -.26], [.08, -.07], [-.08, -.07]])) : ell(0, -.18 * h, (expr === 'ask' ? .045 : .055) * h, (expr === 'ask' ? .05 : .07) * h, 0)], '#5b1020', 1);
    else if (expr === 'smile' || expr === 'happy' || expr === 'cool') P.line(curve(H([[-.11, -.21], [0, -.15], [.11, -.21]])), 1.1);
    else if (expr === 'smug') P.line(curve(H([[-.09, -.18], [.02, -.17], [.11, -.22]])), 1.1);
    else if (expr === 'chew' || expr === 'chew2') P.line(curve(H([[-.09, -.18], [-.03, -.15], [.03, -.19], [.09, -.16]])), 1.1);
    else P.line(seg([-.07 * h, -.18 * h], [.07 * h, -.18 * h]), 1.1);
  }
  function drawHead(P, g, ch, S, expr, o) {
    if (o.view === 'back') return drawHeadBack(P, g, ch, S, expr, o);
    const fv = headView(S, o);
    if (fv > .01) return drawHeadFront(P, g, ch, S, expr, o, fv < .99);
    const h = ch.head, base = S.headBase, ang = S.headAng;
    const f = ch.face || {}, hair = ch.hair || {}, acc = ch.acc || {}, hat = ch.hat;
    g.save(); g.translate(base[0], base[1]);
    // Ep01 §19: head.flip, a glance back over the near shoulder: the profile head mirrored about the neck (its tilt kept:
    // + = chin down for the way it now looks; head.fx shifts it, in head heights, along the new look)
    const hfl = (S.p.head || {}).flip;
    if (hfl) { const ht = ((S.p.head || {}).tilt || 0) * D2R; g.rotate(ang - 2 * ht); g.translate(-((S.p.head || {}).fx || 0) * h, 0); g.scale(-1, 1); } else g.rotate(ang);
    const H = pts => S_(pts, h);
    // hair behind the head
    P.set('hair');
    if (hair.type === 'long') P.ink(blob(H([[-.2, -.5], [-.30, -.94], [-.62, -.78], [-.64, -.2], [-.60, .5], [-.72, 1.3], [-.60, 1.9], [-.34, 1.7], [-.36, .9], [-.24, .2]])));
    if (hair.type === 'puffs') P.ink([circ(-.36 * h, -.98 * h, .30 * h), circ(.12 * h, -1.14 * h, .27 * h)]);
    if (hair.type === 'afro') P.ink(circ(-.18 * h, -1.04 * h, .74 * h));
    if (hair.type === 'bun') { P.shape([circ(-.36 * h, -1.02 * h, .25 * h)], hair.color, .5); P.line(arcP(-.36 * h, -1.02 * h, .14 * h, 2.4, 4.4), .8); }
    P.set('head');
    const head = blob(H(headShape(ch)));
    const nose = blob(H(NOSE[f.nose] || NOSE.long));
    const ear = f.ear ? ell(-.06 * h, -.44 * h, .11 * h, .14 * h, 0) : null;
    P.shape([head, nose], ch.skin, 0);
    // face lines
    P.set('face');
    const nz = NOSE[f.nose] || NOSE.long;
    P.line(curve(H([nz[nz.length - 2], nz[nz.length - 1], [.34, -.34]])), .9);
    if (ear) { P.shape([ear], ch.skin, 0); P.line(arcP(-.05 * h, -.44 * h, .07 * h, -1.2, 1.4, false), .9); }
    if (f.cheek) P.deco(gg => { gg.fillStyle = f.cheek; gg.fill(ell(.20 * h, -.30 * h, .08 * h, .05 * h, 0)); });
    const ey = [.22 * h, (f.eyeY || -.56) * h];
    const E = o.blink ? 'shut' : (EYE[expr] || 'dot');
    if (acc.glasses !== 'sun') {
      drawEye(P, ey[0], ey[1], h, E, 1);
      if (f.lash) P.line(seg([ey[0] + .03 * h, ey[1] - .04 * h], [ey[0] + .10 * h, ey[1] - .09 * h]), .9);
    }
    if (f.brow) { const xb = XBROW[expr]; if (xb) P.line(curve(H([[.10, -.70 + xb[0]], [.20, -.74 + xb[1]], [.32, -.70 + xb[2]]])), f.brow > 1 ? 2.6 : 1.3);
      else { const bl = browLift(expr); P.line(curve(H([[.10, -.70 + bl], [.20, -.74 + bl], [.32, -.70 + bl * .4]])), f.brow > 1 ? 2.6 : 1.3); } }
    if (f.beard) drawBeard(P, h, 'profile', typeof f.beard === 'string' ? f.beard : hair.color || INK);
    if (f.tache === 'pencil') P.line(curve(H([[.27, -.235], [.38, -.252], [.47, -.236]])), 2.1);
    P.set('mouth'); mouthProfile(P, h, expr); P.set('face');
    if (f.lips && expr !== 'shout' && expr !== 'o' && expr !== 'grin') P.deco(gg => { gg.fillStyle = f.lips; gg.fill(blob(H([[.24, -.20], [.37, -.22], [.36, -.15], [.26, -.14]]))); });
    // hair on top
    P.set('hair');
    const HT = hair.type;
    if (HT === 'hightop') P.ink(blob(H([[-.42, -.40], [-.46, -.9], [-.42, -1.62, 1], [.32, -1.66, 1], [.36, -1.0], [.34, -.80], [.12, -.80], [-.04, -.66], [-.22, -.46]])));
    else if (HT === 'bob') P.ink(blob(H([[-.48, -.06], [-.54, -.6], [-.34, -1.02], [.04, -1.12], [.36, -.98], [.46, -.76], [.46, -.64, 1], [.12, -.66], [-.04, -.58], [-.14, -.30], [-.18, -.04, 1]])));
    else if (HT === 'long') P.ink(blob(H([[-.22, -.40], [-.04, -.70], [.30, -.78], [.42, -.84], [.24, -1.04], [-.12, -1.08], [-.48, -.92], [-.58, -.56], [-.44, -.30]])));
    else if (HT === 'crew') P.ink(blob(H([[-.42, -.50], [-.38, -.90], [-.02, -1.08], [.30, -.98], [.38, -.82], [.20, -.84], [-.10, -.74], [-.28, -.50]])));
    else if (HT === 'bald') {
      P.ink(blob(H([[-.42, -.18], [-.47, -.50], [-.40, -.66], [-.33, -.60], [-.37, -.42], [-.30, -.20]])));
      P.hl(arcP(-.02 * h, -.62 * h, .32 * h, -2.2, -1.5), 1.2);
    }
    else if (HT === 'puffs') P.ink(blob(H([[-.42, -.50], [-.38, -.88], [.06, -1.04], [.34, -.88], [.34, -.78], [.04, -.80], [-.24, -.62]])));
    else if (HT === 'curls') P.ink([circ(-.40 * h, -.36 * h, .11 * h), circ(-.47 * h, -.52 * h, .12 * h), circ(-.35 * h, -.23 * h, .09 * h), circ(-.45 * h, -.68 * h, .11 * h), circ(-.30 * h, -.78 * h, .1 * h)]);
    else if (HT === 'bun') { P.shape([blob(H([[-.44, -.34], [-.48, -.70], [-.30, -.98], [.04, -1.06], [.30, -.94], [.40, -.76], [.24, -.78], [.04, -.72], [-.14, -.58], [-.24, -.36]]))], hair.color, .5); P.line(curve(H([[.22, -.88], [-.06, -.94], [-.30, -.82]])), .8); }
    else if (HT === 'afro') P.ink(blob(H([[-.40, -.40], [-.42, -.84], [-.14, -1.0], [.22, -.96], [.38, -.80], [.18, -.80], [-.02, -.68], [-.22, -.44]])));
    else if (HT === 'mop') P.ink(blob(H([[-.44, -.34], [-.50, -.80], [-.26, -1.08], [.12, -1.12], [.42, -.98], [.56, -.70], [.48, -.50, 1], [.38, -.60], [.30, -.50, 1], [.20, -.64], [.02, -.64], [-.20, -.40]])));
    else if (HT === 'side') hairSide(P, h, 'profile', hair.color || INK);
    else if (HT === 'trim') hairTrim(P, h, 'profile', hair.color || INK);
    if (f.tache && f.tache !== 'pencil') P.ink(blob(H([[.24, -.28], [.50, -.30], [.50, -.20], [.40, -.22], [.26, -.20]])));
    if (acc.earring) P.dot(-.04 * h, -.30 * h, .045 * h, PAL.yellow);
    if (acc.hoops) { P.set('face'); P.line(circ(-.05 * h, -.19 * h, .10 * h), 2.4, acc.hoops); }
    // hats
    if (hat) {
      P.set('hat');
      if (hat.type === 'bucket') {
        // a real bucket: flat-topped crown, and a soft brim that goes all the way round and droops at both ends
        const crown = blob(H([[-.44, -.70], [-.42, -1.02], [-.30, -1.13, 1], [.24, -1.13, 1], [.36, -1.02], [.40, -.72]]));
        const brim = blob(H([[-.86, -.34], [-.66, -.62], [-.30, -.76], [.10, -.78], [.52, -.72], [.82, -.52], [.92, -.34], [.82, -.32], [.62, -.50], [.24, -.63], [-.22, -.63], [-.58, -.50], [-.80, -.28]]));
        P.shape([crown, brim], hat.color, 0);
        P.line(curve(H([[-.44, -.80], [0, -.83], [.40, -.80]])), 1);
        P.line(curve(H([[-.70, -.40], [-.30, -.62], [.20, -.64], [.72, -.42]])), .7);
        P.line(curve(H([[-.20, -1.0], [.08, -1.03]])), .7);
      } else if (hat.type === 'bobble') {
        g.save(); g.translate(0, -.1 * h);   // worn above the eyes
        const dome = blob(H([[-.50, -.58], [-.48, -.96], [-.16, -1.14], [.22, -1.08], [.44, -.84], [.46, -.58]]));
        const band = blob(H([[-.53, -.48, 1], [.49, -.52, 1], [.48, -.70, 1], [-.52, -.68, 1]]));
        P.shape([dome, band], hat.color, 0);
        P.line(curve(H([[-.52, -.68], [0, -.72], [.48, -.70]])), .9);
        for (let i = 0; i < 6; i++) { const x = -.42 + i * .17; P.line(seg(H([[x, -.53]])[0], H([[x + .01, -.65]])[0]), .7); }
        P.shape([circ(-.12 * h, -1.22 * h, .17 * h)], hat.pom || '#fff', .5);
        P.line(curve(H([[-.20, -1.24], [-.12, -1.18], [-.04, -1.25]])), .7);
        g.restore();
      } else if (hat.type === 'kepi') drawKepi(P, g, hat, h, 'profile', hatTiltOf(S, o, hat), undefined, hatLiftOf(S));
    }
    if (acc.cap) {
      P.set('hat');
      const back = acc.capBack ? -1 : 1;
      const crown = blob(H([[-.46, -.68], [-.40, -1.0], [.02, -1.13], [.34, -1.0], [.42, -.72]]));
      const brim = blob(H([[.30 * back, -.70], [.86 * back, -.70], [.84 * back, -.62], [.30 * back, -.60]]));
      P.shape([crown, brim], acc.cap, 0);
      P.line(curve(H([[-.40, -.72], [0, -.74], [.40, -.72]])), .9);
      P.line(curve(H([[-.02, -1.12], [-.04, -.92], [-.02, -.74]])), .8);
      P.dot(-.01 * h, -1.13 * h, .05 * h);
    }
    if (acc.glasses === 'sun') {
      P.set('face');
      P.ink(blob(H([[.04, -.64], [.44, -.66], [.44, -.52], [.32, -.46], [.14, -.47], [.04, -.54]])));
      P.line(seg(H([[.04, -.60]])[0], H([[-.18, -.58]])[0]), 1.4);
      P.hl(seg(H([[.12, -.60]])[0], H([[.20, -.60]])[0]), 1.3);
    } else if (acc.glasses === 'round') {
      P.set('face');
      P.line(circ(.25 * h, -.55 * h, .12 * h), 1.2); P.line(seg(H([[.13, -.56]])[0], H([[-.10, -.52]])[0]), 1.2);
    } else if (acc.glasses === 'huge') {
      P.set('face');
      P.line(circ(.25 * h, -.54 * h, .21 * h), 1.9); P.line(seg(H([[.04, -.58]])[0], H([[-.12, -.50]])[0]), 1.5);
      P.hl(arcP(.25 * h, -.54 * h, .15 * h, -2.5, -1.9), 1.2);
    }
    g.restore();
  }
  // the head turned to camera (or, with smear, the one in-between drawing: stretched, speed lines)
  function drawHeadFront(P, g, ch, S, expr, o, smear) {
    const h = ch.head, f = ch.face || {}, hair = ch.hair || {}, acc = ch.acc || {}, hat = ch.hat;
    const fw = (f.fw || 1) * (ch.id === 'mo' ? 1.06 : 1);
    const H = pts => pts.map(q => [q[0] * fw * h, q[1] * h, q[2]]);
    g.save(); g.translate(S.headBase[0], S.headBase[1]); g.rotate(S.headAng * .6); g.translate(-.02 * h, 0);
    if (smear) { g.translate(.12 * h, 0); g.scale(1.3, .94); }
    const E = smear ? 'line' : (o.blink ? 'shut' : (EYE[expr] || 'dot'));
    const ex = .15 * h * fw, ey = (f.eyeY || -.54) * h;
    P.set('hair');
    if (hair.type === 'afro') P.ink(circ(0, -1.0 * h, .76 * h));
    if (hair.type === 'bun') P.shape([circ(0, -1.16 * h, .22 * h)], hair.color, .5);
    if (hair.type === 'puffs') P.ink([circ(-.40 * fw * h, -.98 * h, .27 * h), circ(.40 * fw * h, -.98 * h, .27 * h)]);
    P.set('head');
    const head = blob(H([[-.30, .02], [-.40, -.24], [-.43, -.60], [-.32, -.92], [0, -1.03], [.32, -.92], [.43, -.60], [.40, -.24], [.30, .02], [0, .10]]));
    const ears = f.ear ? [ell(-.43 * fw * h, -.44 * h, .09 * h, .13 * h, 0), ell(.43 * fw * h, -.44 * h, .09 * h, .13 * h, 0)] : [];
    P.shape([head].concat(ears), ch.skin, 0);
    P.set('face');
    if (f.ear) { P.line(arcP(-.43 * fw * h, -.44 * h, .05 * h, 1.8, 4.5), .8); P.line(arcP(.43 * fw * h, -.44 * h, .05 * h, -1.4, 1.4), .8); }
    if (f.cheek) P.deco(gg => { gg.fillStyle = f.cheek; gg.fill(ell(-.25 * fw * h, -.30 * h, .07 * h, .045 * h, 0)); gg.fill(ell(.25 * fw * h, -.30 * h, .07 * h, .045 * h, 0)); });
    if (acc.glasses !== 'sun') for (const sx of [-1, 1]) drawEye(P, sx * ex, ey, h, E, sx);
    if (f.brow) { const xb = XBROW[expr];
      if (xb) for (const sx of [-1, 1]) P.line(curve([[sx * (ex - .07 * h), ey - .14 * h + xb[2] * h], [sx * ex, ey - .18 * h + xb[1] * h], [sx * (ex + .08 * h), ey - .15 * h + xb[0] * h]]), f.brow > 1 ? 2.6 : 1.3);
      else { const bl = browLift(expr) * h; for (const sx of [-1, 1]) P.line(curve([[sx * (ex - .07 * h), ey - .14 * h + bl], [sx * ex, ey - .18 * h + bl], [sx * (ex + .08 * h), ey - .15 * h + bl * .4]]), f.brow > 1 ? 2.6 : 1.3); } }
    if (f.nose === 'big' || f.nose === 'bulb') { P.shape([ell(0, -.33 * h, .1 * h, .085 * h, 0)], ch.skin, 0); P.line(arcP(0, -.33 * h, .1 * h, .35, Math.PI - .35), 1); }
    else if (f.nose === 'button') P.line(arcP(0, -.36 * h, .045 * h, .3, Math.PI - .3), 1);
    else if (f.nose === 'beak') { P.shape([blob(H([[-.05, -.52], [.05, -.52], [.11, -.33], [.04, -.25], [-.04, -.25], [-.11, -.33]]))], ch.skin, 0); P.line(curve(H([[-.11, -.32], [-.06, -.26], [0, -.25], [.06, -.26], [.11, -.32]])), 1); P.line(curve(H([[.05, -.50], [.09, -.38]])), .8); }
    else if (f.nose === 'sam') { P.line(curve([[.02 * h, -.52 * h], [.07 * h, -.37 * h], [.03 * h, -.31 * h], [-.04 * h, -.31 * h]]), 1); P.line(arcP(-.07 * h, -.335 * h, .03 * h, .2, 2.6), .8); }
    else P.line(curve([[.02 * h, -.50 * h], [.06 * h, -.36 * h], [-.03 * h, -.32 * h]]), 1);
    if (f.beard) drawBeard(P, h, 'front', typeof f.beard === 'string' ? f.beard : hair.color || INK, fw);
    if (f.tache === 'pencil') P.line(curve([[-.15 * fw * h, -.235 * h], [0, -.25 * h], [.15 * fw * h, -.235 * h]]), 2.1);
    P.set('mouth'); mouthFront(P, h, smear ? 'o' : expr); P.set('face');
    if (f.tache && f.tache !== 'pencil') P.ink(blob(H([[-.20, -.24], [-.04, -.30], [0, -.27], [.04, -.30], [.20, -.24], [.16, -.19], [0, -.23], [-.16, -.19]])));
    if (acc.glasses === 'round' || acc.glasses === 'huge') {
      const r = (acc.glasses === 'huge' ? .2 : .12) * h, w = acc.glasses === 'huge' ? 1.8 : 1.2;
      for (const sx of [-1, 1]) { P.line(circ(sx * ex, ey, r), w); P.line(seg([sx * (ex + r), ey - .02 * h], [sx * .43 * fw * h, ey + .04 * h]), w * .8); P.hl(arcP(sx * ex, ey, r * .7, -2.4, -1.8), 1.1); }
      P.line(curve([[-ex + r, ey], [0, ey - .04 * h], [ex - r, ey]]), w);
    } else if (acc.glasses === 'sun') { P.ink([ell(-ex, ey, .14 * h, .1 * h, 0), ell(ex, ey, .14 * h, .1 * h, 0)]); P.line(seg([-ex + .1 * h, ey - .03 * h], [ex - .1 * h, ey - .03 * h]), 1.4); }
    if (acc.hoops) for (const sx of [-1, 1]) P.line(circ(sx * .45 * fw * h, -.22 * h, .1 * h), 2.4, acc.hoops);
    P.set('hair');
    const T = hair.type;
    if (T === 'curls') P.ink([-1, 1].reduce((a, sx) => a.concat([circ(sx * .42 * fw * h, -.52 * h, .1 * h), circ(sx * .44 * fw * h, -.67 * h, .11 * h), circ(sx * .38 * fw * h, -.38 * h, .08 * h)]), []));
    else if (T === 'bob') P.ink([blob(H([[-.48, -.08], [-.52, -.56], [-.42, -.80], [-.22, -.72], [-.30, -.30], [-.34, -.08]])), blob(H([[.48, -.08], [.52, -.56], [.42, -.80], [.22, -.72], [.30, -.30], [.34, -.08]])), blob(H([[-.40, -.72], [0, -.84], [.40, -.72], [.30, -.62], [.10, -.66], [-.10, -.60], [-.30, -.64]]))]);
    else if (T === 'bun') { P.shape([blob(H([[-.44, -.46], [-.44, -.80], [-.26, -1.0], [0, -1.06], [.26, -1.0], [.44, -.80], [.44, -.46], [.36, -.64], [.14, -.76], [0, -.70], [-.14, -.76], [-.36, -.64]]))], hair.color, .5); P.line(seg([0, -.78 * h], [0, -.98 * h]), .8); }
    else if (T === 'afro') P.ink(blob(H([[-.42, -.56], [-.40, -.86], [-.20, -.98], [0, -1.0], [.20, -.98], [.40, -.86], [.42, -.56], [.30, -.70], [0, -.78], [-.30, -.70]])));
    else if (T === 'bald') { for (const sx of [-1, 1]) P.ink(blob(H([[sx * .44, -.28], [sx * .47, -.56], [sx * .40, -.68], [sx * .35, -.58], [sx * .40, -.32]]))); P.hl(arcP(0, -.70 * h, .30 * h, -2.4, -1.7), 1.2); }
    else if (T === 'mop') P.ink(blob(H([[-.46, -.36], [-.50, -.78], [-.32, -1.06], [0, -1.12], [.32, -1.06], [.50, -.78], [.46, -.36], [.40, -.50], [.28, -.48, 1], [.20, -.58], [.08, -.48, 1], [-.02, -.60], [-.14, -.48, 1], [-.24, -.58], [-.36, -.46, 1], [-.42, -.50]])));
    else if (T === 'puffs') P.ink(blob(H([[-.42, -.56], [-.36, -.88], [0, -.98], [.36, -.88], [.42, -.56], [.30, -.72], [0, -.80], [-.30, -.72]])));
    else if (T === 'side') hairSide(P, h, 'front', hair.color || INK, fw);
    else if (T === 'trim') hairTrim(P, h, 'front', hair.color || INK, fw);
    else if (T && T !== 'none') P.ink(blob(H([[-.44, -.50], [-.38, -.90], [0, -1.06], [.38, -.90], [.44, -.50], [.30, -.70], [0, -.80], [-.30, -.70]])));
    if (hat) {
      P.set('hat');
      if (hat.type === 'bucket') {
        P.shape([blob(H([[-.40, -.72], [-.38, -1.04], [-.26, -1.14, 1], [.26, -1.14, 1], [.38, -1.04], [.40, -.72]])), blob(H([[-.86, -.40], [-.62, -.72], [0, -.84], [.62, -.72], [.86, -.40], [.74, -.36], [.40, -.58], [0, -.64], [-.40, -.58], [-.74, -.36]]))], hat.color, 0);
        P.line(curve(H([[-.38, -.81], [0, -.86], [.38, -.81]])), 1);
        P.line(curve(H([[-.70, -.46], [0, -.72], [.70, -.46]])), .7);
      } else if (hat.type === 'bobble') {
        g.save(); g.translate(0, -.12 * h);
        P.shape([blob(H([[-.47, -.62], [-.44, -.96], [-.20, -1.12], [0, -1.15], [.20, -1.12], [.44, -.96], [.47, -.62]])), blob(H([[-.50, -.50, 1], [.50, -.50, 1], [.50, -.70, 1], [-.50, -.70, 1]]))], hat.color, 0);
        P.line(curve(H([[-.50, -.70], [0, -.72], [.50, -.70]])), .9);
        for (let i = 0; i < 7; i++) { const x = -.42 + i * .14; P.line(seg([x * fw * h, -.53 * h], [x * fw * h, -.67 * h]), .7); }
        P.shape([circ(0, -1.24 * h, .17 * h)], hat.pom || '#fff', .5);
        g.restore();
      } else if (hat.type === 'kepi') drawKepi(P, g, hat, h, 'front', hatTiltOf(S, o, hat), fw, hatLiftOf(S));
    }
    if (acc.cap) {   // Ep01 §7: the workers' plain cap from the front: crown, button, the peak seen edge-on over the brow
      P.set('hat');
      P.shape([blob(H([[-.47, -.66], [-.45, -.96], [-.22, -1.11], [.22, -1.11], [.45, -.96], [.47, -.66]])), blob(H([[-.52, -.70, 1], [.52, -.70, 1], [.46, -.58], [0, -.55], [-.46, -.58]]))], acc.cap, 0);
      P.line(curve(H([[-.50, -.69], [0, -.72], [.50, -.69]])), .9);
      P.line(curve(H([[0, -1.11], [-.02, -.90], [0, -.72]])), .7);
      P.dot(0, -1.12 * h, .05 * h);
    }
    g.restore();
    if (smear) {
      g.save(); g.translate(S.headBase[0], S.headBase[1]); g.rotate(S.headAng * .6);
      P.set('face');
      for (let i = 0; i < 3; i++) { const y = (-.30 - i * .26) * h; P.line(seg([.66 * h, y], [(1.02 - i * .1) * h, y]), 1.1); }
      g.restore();
    }
  }

  // ------------------------------------------------------------------ Brain Dose Episode 01 additions
  // Everything below is used only by the Ep01 cast (sam, guard, futuresam) or by new opts (view, shoes, scuff,
  // holdF/holdB, hatTilt); no round 1-3 character reaches these paths.
  // the reserved shoe yellow: POPW's `shoe`/`shoeShade` when World has them, else Look's final values
  function shoeYellow() {
    const C = W.POPW && W.POPW.C;
    return { c: (C && C.shoe) || EP01.shoe, d: (C && C.shoeShade) || EP01.shoeShade };
  }
  function mixHex(a, b, k) {
    const A = hex6(a), B = hex6(b); if (!A || !B) return a;
    const x = parseInt(A.slice(1), 16), y = parseInt(B.slice(1), 16);
    return '#' + [16, 8, 0].map(s => Math.round(((x >> s) & 255) * (1 - k) + ((y >> s) & 255) * k).toString(16).padStart(2, '0')).join('');
  }
  // a colour treatment for a whole figure: fills blend toward t.fill by t.k; lines take t.line (t.face on the face)
  function mkTint(t) {
    const cache = {};
    return {
      // dark colours (hair, beard) drift toward a dark lavender instead of lightening, so the tint never reads as grey hair
      fill: c => { const k = hex6(c); if (!k) return c; if (cache[k]) return cache[k];
        const n = parseInt(k.slice(1), 16), lum = (0.299 * (n >> 16) + 0.587 * ((n >> 8) & 255) + 0.114 * (n & 255)) / 255;
        return (cache[k] = mixHex(k, lum < 0.3 ? (t.dark || t.face || t.fill) : t.fill, t.k)); },
      line: part => (part === 'face' || part === 'mouth') ? (t.face || t.line) : t.line
    };
  }
  // ---- hair: 'side' (Sam: side part, a cowlick at the crown) and 'trim' (the guard: short grey sides under the kepi)
  function hairSide(P, h, view, col, fw) {
    fw = fw || 1;
    const H = pts => pts.map(q => [q[0] * fw * h, q[1] * h, q[2]]), lite = shade(col, .28);
    if (view === 'profile') {
      P.ink(blob(H([[-.24, -.24], [-.40, -.36], [-.47, -.62], [-.41, -.88], [-.22, -1.05], [.06, -1.11], [.31, -1.05], [.45, -.92], [.48, -.80],
        [.38, -.78], [.24, -.83], [.10, -.80], [.03, -.70], [.07, -.56], [.06, -.42], [.0, -.40], [-.03, -.56], [-.12, -.62], [-.20, -.44]])), col);
      P.ink(blob(H([[-.31, -1.0], [-.38, -1.18], [-.29, -1.12], [-.22, -1.21], [-.17, -1.04]])), col);
      P.line(curve(H([[.30, -.98], [.12, -1.0], [-.06, -.96]])), .8, lite);
    } else if (view === 'front') {
      P.ink(blob(H([[-.45, -.42], [-.46, -.78], [-.30, -1.0], [-.04, -1.10], [.24, -1.07], [.42, -.93], [.47, -.70], [.45, -.42], [.40, -.56], [.36, -.74],
        [.22, -.82], [.02, -.80], [-.14, -.85], [-.26, -.78], [-.36, -.60], [-.40, -.44]])), col);
      P.ink(blob(H([[-.12, -1.07], [-.17, -1.23], [-.06, -1.15], [.01, -1.22], [.03, -1.08]])), col);
      P.line(curve(H([[-.20, -1.03], [-.22, -.94], [-.25, -.84]])), 1, lite);
    } else {
      P.ink(blob(H([[-.44, -.30], [-.46, -.70], [-.30, -.99], [0, -1.09], [.30, -.99], [.46, -.70], [.44, -.30], [.30, -.15], [0, -.11], [-.30, -.15]])), col);
      P.ink(blob(H([[-.12, -1.06], [-.17, -1.22], [-.06, -1.14], [.01, -1.21], [.03, -1.07]])), col);
      P.line(curve(H([[-.08, -.90], [.02, -.96], [.08, -.88], [.0, -.84], [-.04, -.88]])), .9, lite);
    }
  }
  function hairTrim(P, h, view, col, fw) {
    fw = fw || 1;
    const H = pts => pts.map(q => [q[0] * fw * h, q[1] * h, q[2]]);
    if (view === 'profile') P.ink(blob(H([[-.26, -.26], [-.42, -.40], [-.47, -.66], [-.38, -.80], [.06, -.80], [.06, -.62], [.03, -.48], [-.02, -.44], [-.06, -.58], [-.16, -.60], [-.22, -.44]])), col);
    else if (view === 'front') for (const sx of [-1, 1]) P.ink(blob(H([[sx * .43, -.40], [sx * .47, -.66], [sx * .40, -.80], [sx * .30, -.80], [sx * .36, -.62], [sx * .38, -.44]])), col);
    else P.ink(blob(H([[-.44, -.36], [-.46, -.78], [.46, -.78], [.44, -.36], [.30, -.22], [0, -.18], [-.30, -.22]])), col);
  }
  // ---- a short neat beard and moustache (drawn under the mouth line, so every mouth still reads)
  function drawBeard(P, h, view, col, fw) {
    fw = fw || 1;
    const H = pts => pts.map(q => [q[0] * fw * h, q[1] * h, q[2]]);
    if (view === 'profile') {
      P.shape([blob(H([[-.06, -.32], [.03, -.30], [.10, -.17], [.20, -.115], [.31, -.12], [.38, -.10], [.41, -.04], [.37, .03], [.24, .085], [.06, .085], [-.12, .02], [-.16, -.16]])),
        blob(H([[.25, -.212], [.33, -.236], [.43, -.236], [.46, -.206], [.40, -.198], [.32, -.20], [.26, -.193]]))], col, 0);
    } else {
      P.shape([blob(H([[-.42, -.40], [-.36, -.18], [-.22, -.105], [-.08, -.12], [0, -.105], [.08, -.12], [.22, -.105], [.36, -.18], [.42, -.40], [.44, -.24], [.34, .03], [0, .15], [-.34, .03], [-.44, -.24]])),
        blob(H([[-.15, -.215], [0, -.25], [.15, -.215], [.12, -.193], [0, -.21], [-.12, -.193]]))], col, 0);
    }
  }
  // ---- the guard's kepi: a tall tapered crown, ink band, small visor, an ochre braid and button.
  //      tilt (deg) turns it about the top of the head: 0 straight, ~6 slightly crooked.
  function drawKepi(P, g, hat, h, view, tilt, fw, lift) {
    fw = fw || 1;
    const H = pts => pts.map(q => [q[0] * fw * h, q[1] * h, q[2]]), band = hat.band || INK, braid = hat.braid || '#D8A84E';
    g.save(); if (lift) g.translate(0, -lift); g.translate(0, -.80 * h); g.rotate((tilt || 0) * D2R); g.translate(0, .80 * h);
    if (view === 'profile') {
      P.shape([blob(H([[-.47, -.72, 1], [-.43, -1.42], [-.36, -1.55], [.22, -1.49], [.31, -1.41], [.41, -.72, 1]]))], hat.color, 0);
      P.line(curve(H([[-.38, -1.50], [-.06, -1.50], [.26, -1.45]])), .8);
      P.shape([blob(H([[-.48, -.71, 1], [.43, -.71, 1], [.42, -.93, 1], [-.47, -.93, 1]]))], band, 0);
      P.line(seg(H([[-.46, -.985]])[0], H([[.41, -.985]])[0]), 1.5, braid);
      P.shape([blob(H([[.30, -.74], [.52, -.75], [.70, -.69], [.73, -.63], [.58, -.645], [.36, -.68]]))], band, 0);
      P.hl(curve(H([[.44, -.73], [.60, -.70]])), 1);
      P.dot(.35 * h, -.83 * h, .042 * h, braid);
    } else {
      P.shape([blob(H([[-.44, -.72, 1], [-.41, -1.42], [-.34, -1.52], [.34, -1.52], [.41, -1.42], [.44, -.72, 1]]))], hat.color, 0);
      P.line(curve(H([[-.34, -1.51], [0, -1.48], [.34, -1.51]])), .8);
      P.shape([blob(H([[-.45, -.71, 1], [.45, -.71, 1], [.44, -.93, 1], [-.44, -.93, 1]]))], band, 0);
      P.line(seg(H([[-.43, -.985]])[0], H([[.43, -.985]])[0]), 1.5, braid);
      if (view === 'front') {
        P.shape([blob(H([[-.40, -.73], [0, -.75], [.40, -.73], [.31, -.65], [0, -.60], [-.31, -.65]]))], band, 0);
        P.hl(curve(H([[-.14, -.70], [.10, -.70]])), 1);
        P.dot(0, -.83 * h, .048 * h, braid);
      } else P.line(seg(H([[0, -1.0]])[0], H([[0, -1.48]])[0]), .8);
    }
    g.restore();
  }
  function hatTiltOf(S, o, hat) { const b = o.hatTilt != null ? o.hatTilt : S.p.hatTilt != null ? S.p.hatTilt : (hat.tilt || 0); return S.fol && S.fol.hat ? b + S.fol.hat : b; }
  const hatLiftOf = S => (S.fol && S.fol.hatLift) || 0;   // v2: the kepi lags up off the head for a drawing
  // ---- the head from behind (opts.view 'back')
  function drawHeadBack(P, g, ch, S, expr, o) {
    const h = ch.head, f = ch.face || {}, hair = ch.hair || {}, hat = ch.hat, fw = f.fw || 1;
    const H = pts => pts.map(q => [q[0] * fw * h, q[1] * h, q[2]]);
    g.save(); g.translate(S.headBase[0], S.headBase[1]); g.rotate(S.headAng * .6);
    P.set('head');
    const head = blob(H([[-.30, .02], [-.40, -.24], [-.43, -.60], [-.32, -.92], [0, -1.03], [.32, -.92], [.43, -.60], [.40, -.24], [.30, .02], [0, .10]]));
    const ears = f.ear ? [ell(-.43 * fw * h, -.44 * h, .09 * h, .13 * h, 0), ell(.43 * fw * h, -.44 * h, .09 * h, .13 * h, 0)] : [];
    P.shape([head].concat(ears), ch.skin, 0);
    P.set('face');
    if (f.ear) { P.line(arcP(-.43 * fw * h, -.44 * h, .05 * h, -1.4, 1.4), .8); P.line(arcP(.43 * fw * h, -.44 * h, .05 * h, 1.8, 4.5), .8); }
    if (f.beard) for (const sx of [-1, 1]) P.shape([blob(H([[sx * .40, -.30], [sx * .45, -.16], [sx * .36, .02], [sx * .30, -.08]]))], typeof f.beard === 'string' ? f.beard : hair.color || INK, 0);
    P.set('hair');
    if (hair.type === 'side') hairSide(P, h, 'back', hair.color || INK, fw);
    else if (hair.type === 'trim') hairTrim(P, h, 'back', hair.color || INK, fw);
    else if (hair.type && hair.type !== 'bald' && hair.type !== 'none') P.ink(blob(H([[-.44, -.28], [-.47, -.72], [-.30, -1.0], [0, -1.08], [.30, -1.0], [.47, -.72], [.44, -.28], [0, -.14]])), hair.color === '#ffffff' ? hair.color : undefined);
    if (hat && hat.type === 'kepi') { P.set('hat'); drawKepi(P, g, hat, h, 'back', -hatTiltOf(S, o, hat), fw, hatLiftOf(S)); }
    g.restore();
  }
  // ---- Ep01 shoes. type 'lace': a plain low lace-up, no logo. Fields: color ('shoe' = the reserved yellow),
  //      shade ('shoeShade'), sole, lace, worn (battered: creases, scuffs, a frayed lace), scuff (0|1|2: the
  //      2-drawing toe mark of the last shot), polish (the guard), untied (loose lace ends).
  // v2: a foot in a sock (Sam's oatmeal socks, the pilot's start): no sole, a soft heel and toe, the sole a shade darker
  // Ep01 full production: the sock reads as fabric by its shape, not as a pale sneaker. No sole edge; a foot shorter and
  // lower than a shoe with a soft toe bump; the ankle shows (drawLegs lifts the trouser hem .06 shoe above the ankle
  // point on a socked foot) with a ribbed cuff band: rib lines along the shin and a cuff seam. sock.shin = the shin
  // direction (foot-local, unit, ankle to knee), wa = the half-width of the ankle.
  function drawSock(P, g, sh, k, G, shin, wa) {
    const col = sh.color || '#cfc8bc', shd = sh.shade || shade(col, -.14);
    const u = shin || [0, -1], n = [-u[1], u[0]], w = wa || .09 * k;   // n points to the toe for an upright shin
    const at = (s, t) => [u[0] * s * k + n[0] * t * w, u[1] * s * k + n[1] * t * w];
    const foot = blob([at(.40, 1), at(.02, 1.04), [.22 * k, G - .165 * k], [.40 * k, G - .115 * k], [.52 * k, G - .125 * k], [.615 * k, G - .065 * k],
      [.58 * k, G - .005 * k], [.40 * k, G], [.14 * k, G - .014 * k], [-.10 * k, G], [-.16 * k, G - .03 * k], [-.175 * k, G - .10 * k], at(-.03, -1.05), at(.40, -1)]);
    P.shape([foot], col, 1);
    // the ribbed cuff: from under the hem down to just above the heel; the seam bows a little toward the foot
    const c0 = .10, c1 = -.065;
    P.deco(gg => { gg.save(); gg.clip(foot); gg.fillStyle = pc(shd); gg.globalAlpha = .38;
      gg.fill(curve([at(c1 - .02, -1.3), at(c1 - .035, 0), at(c1 - .02, 1.3), at(c0, 1.3), at(c0, -1.3), at(c1 - .02, -1.3)])); gg.restore(); });
    P.line(curve([at(c1 - .02, -1.0), at(c1 - .035, 0), at(c1 - .02, 1.0)]), .75);
    for (const t of [-.62, -.2, .22, .64]) P.line(seg(at(c0, t), at(c1 + .005, t)), .55, shd);
    // the toe bump: one soft crease where the toes start
    P.line(curve([[.465 * k, G - .118 * k], [.485 * k, G - .085 * k], [.49 * k, G - .05 * k]]), .6, shd);
  }
  function laceCols(sh) {
    const Y = shoeYellow(), col = sh.color === 'shoe' ? Y.c : (sh.color || '#7d6b5d');
    const shd = sh.shade === 'shoeShade' ? Y.d : (sh.shade || shade(col, -.2));
    return { col, shd, sole: sh.sole === 'shoeShade' ? Y.d : (sh.sole || shd), lace: sh.lace || INK };
  }
  function drawLace(P, g, sh, k, G) {
    const C = laceCols(sh), sT = .075 * k, gy = G - sT, cl = -.10 * k, sag = sh.worn ? .035 * k : 0;
    const cb = sh.crushed ? gy - .08 * k : null;   // v2: the heel counter trodden flat (the half-on drawing)
    const up = blob([[-.27 * k, gy + 1, 1], cb != null ? [-.29 * k, gy - .02 * k] : [-.30 * k, (gy + cl) * .5], cb != null ? [-.20 * k, cb] : [-.24 * k, cl + sag], [-.05 * k, cl + .05 * k], [.08 * k, cl + .02 * k], [.17 * k, cl + .07 * k],
      [.33 * k, gy - .20 * k], [.55 * k, gy - .18 * k], [.71 * k, gy - .10 * k], [.75 * k, gy + 1, 1]]);
    const sole = blob([[-.29 * k, gy, 1], [.68 * k, gy, 1], [.77 * k, gy - .02 * k], [.77 * k, G - .02 * k], [.70 * k, G, 1], [-.26 * k, G, 1], [-.29 * k, G - .03 * k]]);
    P.shape([up], C.col, 1);
    P.shape([sole], C.sole, 1);
    // lining inside the collar, toe cap and heel seams
    if (sh.crushed) P.line(curve([[-.26 * k, gy - .03 * k], [-.16 * k, gy - .085 * k], [-.04 * k, cl + .07 * k]]), .8);
    else P.shape([blob([[-.21 * k, cl + .015 * k + sag], [-.05 * k, cl + .055 * k], [.07 * k, cl + .035 * k], [-.04 * k, cl + .09 * k], [-.19 * k, cl + .06 * k + sag]])], C.shd, 0);
    P.line(curve([[.47 * k, gy], [.51 * k, gy - .12 * k], [.63 * k, gy - .145 * k]]), .8);
    P.line(curve([[-.13 * k, gy], [-.12 * k, cl + .16 * k]]), .7);
    // laces: three crossings and a small bow (or loose ends)
    const l0 = [.10 * k, cl + .09 * k], l1 = [.31 * k, gy - .18 * k];
    for (let i = 0; i < 3; i++) { const c = lerp2(l0, l1, .12 + i * .34); P.line(seg(add(c, [-.04 * k, -.025 * k]), add(c, [.035 * k, .045 * k])), .9, C.lace); }
    if (sh.untied) { P.line(curve([[.10 * k, cl + .07 * k], [.04 * k, cl + .18 * k], [.08 * k, gy - .02 * k]]), .9, C.lace); P.line(curve([[.12 * k, cl + .07 * k], [.20 * k, cl + .16 * k], [.22 * k, gy - .04 * k]]), .9, C.lace); }
    else {
      P.line(ell(.04 * k, cl + .045 * k, .055 * k, .03 * k, -.5), .85, C.lace); P.line(ell(.15 * k, cl + .045 * k, .055 * k, .03 * k, .5), .85, C.lace);
      P.line(curve([[.10 * k, cl + .07 * k], [.07 * k, cl + .13 * k], [.05 * k, cl + .17 * k]]), .8, C.lace);
      if (sh.worn) P.line(curve([[.11 * k, cl + .07 * k], [.17 * k, cl + .14 * k], [.15 * k, cl + .22 * k], [.18 * k, cl + .25 * k]]), .8, C.lace);
    }
    if (sh.worn) {
      // a lived-in pair: creases over the toes, pale scuffs, a worn heel
      P.line(curve([[.36 * k, gy - .17 * k], [.40 * k, gy - .12 * k], [.38 * k, gy - .06 * k]]), .75);
      P.line(curve([[.43 * k, gy - .17 * k], [.46 * k, gy - .13 * k]]), .7);
      P.deco(gg => { gg.fillStyle = pc(sh.scuffCol || shade(C.col, .32)); gg.fill(ell(.62 * k, gy - .07 * k, .06 * k, .025 * k, -.3)); gg.fill(ell(-.22 * k, gy - .06 * k, .04 * k, .022 * k, .4)); gg.fill(ell(.20 * k, gy - .10 * k, .03 * k, .015 * k, .2)); });
    }
    if (sh.polish) { P.hl(curve([[.42 * k, gy - .165 * k], [.60 * k, gy - .12 * k]]), 1.4); P.hl(curve([[-.25 * k, gy - .09 * k], [-.24 * k, gy - .03 * k]]), 1.1); }
    if (sh.scuff) {
      // the one tiny scuff: ink at 60%, on the toe. Drawing 1: a fleck; drawing 2 on: the mark (about .085 shoe = 10 px at 1080p)
      const m = sh.scuff >= 2 ? blob([[.60 * k, gy - .115 * k], [.66 * k, gy - .125 * k], [.70 * k, gy - .10 * k], [.67 * k, gy - .085 * k], [.63 * k, gy - .095 * k]])
        : ell(.655 * k, gy - .11 * k, .018 * k, .012 * k, .2);
      P.shape([m], 'rgba(22,18,26,0.6)', 0);
    }
  }
  // a shoe seen from the front or from behind (opts.view), any type; sx = which side the foot is on
  function drawShoeEnd(P, g, ch, ank, sx, view) {
    const sh = ch.shoes || {}, k = ch.shoe, G = ch.ankle, lace = sh.type === 'lace';
    if (sh.type === 'sock') {   // v2: a socked foot from the front or behind: a soft rounded toe or heel, no sole
      g.save(); g.translate(ank[0] + sx * .03 * k, ank[1]);
      const tt = view === 'front' ? Math.min(-.02 * k, G - .26 * k) : -.08 * k;
      P.shape([blob([[-.15 * k, G, 1], [-.19 * k, G - .08 * k], [-.13 * k, tt + .04 * k], [0, tt], [.13 * k, tt + .04 * k], [.19 * k, G - .08 * k], [.15 * k, G, 1]])], sh.color || '#cfc8bc', 1);
      P.shape([blob([[-.17 * k, G - .045 * k], [.17 * k, G - .045 * k], [.15 * k, G - .005 * k, 1], [-.15 * k, G - .005 * k, 1]])], sh.shade || shade(sh.color || '#cfc8bc', -.14), 0);
      g.restore(); return;
    }
    const C = lace ? laceCols(sh) : { col: sh.color || '#ffffff', shd: shade(sh.color || '#ffffff', -.2), sole: sh.sole || sh.color || '#ffffff', lace: INK };
    g.save(); g.translate(ank[0] + sx * .03 * k, ank[1]);
    const sT = .075 * k, gy = G - sT, tt = view === 'front' ? Math.min(-.02 * k, G - .30 * k) : -.09 * k;   // front: the toe box only
    const up = blob([[-.18 * k, gy + 1, 1], [-.22 * k, gy - .08 * k], [-.17 * k, tt + .05 * k], [-.07 * k, tt], [.07 * k, tt], [.17 * k, tt + .05 * k], [.22 * k, gy - .08 * k], [.18 * k, gy + 1, 1]]);
    const so = blob([[-.215 * k, gy, 1], [.215 * k, gy, 1], [.225 * k, G - .02 * k], [.20 * k, G, 1], [-.20 * k, G, 1], [-.225 * k, G - .02 * k]]);
    P.shape([up], C.col, 1); P.shape([so], C.sole, 1);
    if (view === 'front') {
      P.shape([blob([[-.06 * k, tt + .01 * k], [.06 * k, tt + .01 * k], [.07 * k, gy - .12 * k], [-.07 * k, gy - .12 * k]])], C.shd, 0);
      for (let i = 0; i < 2; i++) { const y = tt + .04 * k + i * .05 * k; P.line(seg([-.075 * k, y], [.075 * k, y + .012 * k]), .9, C.lace); }
      P.line(curve([[-.17 * k, gy - .02 * k], [0, gy - .12 * k], [.17 * k, gy - .02 * k]]), .8);
      if (sh.scuff && sx > 0) P.shape([ell(.10 * k, gy - .03 * k, (sh.scuff >= 2 ? .045 : .02) * k, .018 * k, -.3)], 'rgba(22,18,26,0.6)', 0);
      if (sh.polish) P.hl(curve([[-.12 * k, gy - .08 * k], [-.04 * k, gy - .11 * k]]), 1.2);
    } else {
      P.line(seg([0, -.06 * k], [0, gy - .01 * k]), .8);
      P.shape([blob([[-.04 * k, -.10 * k], [.04 * k, -.10 * k], [.035 * k, -.03 * k], [-.035 * k, -.03 * k]])], C.shd, .6);
      if (sh.worn) P.deco(gg => { gg.fillStyle = pc(shade(C.col, .32)); gg.fill(ell(-.10 * k * sx, gy - .04 * k, .05 * k, .02 * k, 0)); });
    }
    g.restore();
  }
  // ---- things held in a hand (opts.holdF / holdB or a pose's holdF / holdB). Local frame: the fist points along d.
  //      Returns the prop's working point: the stamp's face, the cup's rim, the spout's tip, the pen's tip,
  //      the card's or plate's centre. A function draws your own prop: (g, {wrist, fist, angle, H, side}) in page px.
  const PROP_WHITE = '#F6EEDC';
  // info.handF / handB: by default .6 hand along the forearm from the wrist; aX.hi 'palm' (Ep01 §11) = the drawn palm's
  // centre; aX.hi 'aim' (Ep01 §18) = the aimed point itself (wrist - ao x H: exact while the arm reaches it, and it moves
  // with the wrist when the reach clamps it)
  function handInfoPt(q, wr, ang, endT, H) {
    if (q.hi === 'palm') return add(wr, rot([.30 * H, 0], ang));
    if (q.hi === 'aim') { const ao = q.ao || [0, 0]; return sub(wr, [ao[0] * H, ao[1] * H]); }
    return endT ? add(wr, mul(endT, H * .6)) : add(wr, rot([.6 * H, 0], ang));
  }
  function drawHeld(P, g, ch, kind, wr, ang, H, q, side) {
    const d = [Math.cos(ang), Math.sin(ang)], n = perp(d), fc = add(wr, mul(d, .30 * H));
    const L = (u, v, c) => { const r = add(fc, add(mul(d, u * H), mul(n, v * H))); return c ? [r[0], r[1], 1] : r; };
    const cardFrame = () => { const w = .94 * q.cs, h = .68 * q.cs * (q.csy || 1), u = q.cu != null ? q.cu : .22 + w / 2, v = q.cv || 0; return { u, v, w: w * H, h: h * H, c: L(u, v) }; };
    if (typeof kind === 'function') {
      P.flush(); const M = o_M0.inverse().multiply(g.getTransform());
      const pt = v => { const r = M.transformPoint(new DOMPoint(v[0], v[1])); return [r.x, r.y]; };
      const a = pt(fc), b = pt(add(fc, d)), arg = { wrist: pt(wr), fist: a, angle: Math.atan2(b[1] - a[1], b[0] - a[0]), H: dist(a, pt(add(fc, mul(d, H)))), side };
      // Ep01 §12: on a key with q.cs (a card held by its edge), the card's frame in page px, for World's movingCard
      // (origin = its centre, 300 wide): card {x, y, rot, s, sy, w, h} (sy < 1: lying flat; World's pose {sy}). The card's x
      // axis runs away from the fist.
      const cc = q.cs ? cardFrame() : null;
      if (q.po && (q.hi === 'aim' || q.hi === 'palm')) arg.pair = pt(add(handInfoPt(q, wr, ang, null, H), q.po));   // Ep01 §18: the held pair's ground point
      if (cc) { const c = pt(cc.c), ex = sub(pt(add(cc.c, d)), c), mir = M.a * M.d - M.b * M.c < 0, w = cc.w * dist(a, pt(add(fc, mul(d, H)))) / H;
        arg.card = { x: c[0], y: c[1], rot: Math.atan2(mir ? -ex[1] : ex[1], mir ? -ex[0] : ex[0]), s: w / 300, sy: q.csy || 1, w, h: w * cc.h / cc.w }; }
      g.save(); g.setTransform(o_M0); const r = kind(g, arg); g.restore();
      // the function may return the prop's centre (page px, [x, y] or {x, y}): that becomes info.propF / propB
      if (r && (Array.isArray(r) || r.x != null)) { const v = M.inverse().transformPoint(new DOMPoint(Array.isArray(r) ? r[0] : r.x, Array.isArray(r) ? r[1] : r.y)); return [v.x, v.y]; }
      return cc ? cc.c : fc;
    }
    if (kind === 'wplate' || kind === 'wdome') {   // Ep01 §11: World's plateUnderGlass parts, which the PAGE draws (nothing here): the
      const k = o_wps;   // plate gripped by its near rim (level, reaching on), the dome hanging from its knob -> plateUnderGlass's origin
      return kind === 'wplate' ? add(fc, [85 * k, 34 * k]) : add(fc, [0, .15 * H + 211 * k]);   // (dome: false) / glassDome's rim
    }
    if (kind === 'stamp') {
      const wood = '#9a6b45';
      P.shape([capsule(L(-.08, 0), L(.62, 0), .14 * H, .10 * H), circ(...L(-.06, 0), .2 * H)], wood, .6);
      P.shape([blob([L(.58, -.40, 1), L(.58, .40, 1), L(.86, .44, 1), L(.86, -.44, 1)])], wood, .6);
      P.shape([blob([L(.86, -.42, 1), L(.86, .42, 1), L(.97, .42, 1), L(.97, -.42, 1)])], INK, 0);
      return L(.97, 0);
    }
    if (kind === 'hammer') {   // Ep01 §7: a claw hammer, the head across the handle's end; -> the striking face (on the +n side:
      const wood = '#9a6b45', steel = '#5d5b63';   // the leading side of an overhand, forward-and-down swing)
      P.shape([capsule(L(-.16, 0), L(1.36, 0), .11 * H, .09 * H)], wood, .6);
      P.shape([blob([L(1.22, -.34, 1), L(1.24, -.08), L(1.46, -.08), L(1.46, .40, 1), L(1.22, .40, 1)]), capsule(L(1.30, -.16), L(1.18, -.42), .08 * H, .05 * H)], steel, .6);
      P.shape([blob([L(1.20, .40, 1), L(1.48, .40, 1), L(1.48, .48, 1), L(1.20, .48, 1)])], INK, 0);
      return L(1.34, .48);
    }
    if (kind === 'pen') {
      P.shape([capsule(L(-.34, .02), L(.70, -.02), .06 * H, .045 * H)], INK, 0);
      P.line(seg(L(-.30, .06), L(-.05, .06)), 1.2, PROP_WHITE);
      return L(.76, -.02);
    }
    if (kind === 'card' && q.cs) {   // Ep01 §12: a bigger card held by its near edge (q.cs size, q.cv its centre across the hand)
      const cc = cardFrame(), w = cc.w / 2 / H, h = cc.h / 2 / H, u = cc.u, v = cc.v, i = .07 * q.cs, j = i * (q.csy || 1);   // q.csy < 1: lying flat
      P.shape([blob([L(u - w, v - h, 1), L(u + w, v - h, 1), L(u + w, v + h, 1), L(u - w, v + h, 1)])], PROP_WHITE, .7);
      P.line(blob([L(u - w + i, v - h + j, 1), L(u + w - i, v - h + j, 1), L(u + w - i, v + h - j, 1), L(u - w + i, v + h - j, 1)]), .6);
      P.line(seg(L(u - w * .47, v + h * .6), L(u + w * .8, v + h * .6)), .9);   // the line to sign on (where World's card has it)
      return cc.c;
    }
    if (kind === 'card') {
      const c = [L(.30, .10, 1), L(1.24, .10, 1), L(1.24, .78, 1), L(.30, .78, 1)];
      P.shape([blob(c)], PROP_WHITE, .7);
      P.line(blob([L(.38, .18, 1), L(1.16, .18, 1), L(1.16, .70, 1), L(.38, .70, 1)]), .6);
      return L(.77, .44);
    }
    if (kind === 'phone') {   // Ep01 §12: the phone lying flat on an open palm (hs 'palm'), screen up; -> the screen centre
      const c = add(wr, [d[0] * .44 * H, d[1] * .44 * H - .20 * H]), an = Math.atan2(d[1], d[0]) + (d[0] < 0 ? Math.PI : 0), u = [Math.cos(an), Math.sin(an)], v = perp(u);
      const Q = (a, b, k) => { const r = add(c, add(mul(u, a * H), mul(v, b * H))); return k ? [r[0], r[1], 1] : r; };
      P.shape([blob([Q(-.44, -.08, 1), Q(.44, -.08, 1), Q(.44, .08, 1), Q(-.44, .08, 1)])], INK, 0);
      P.line(seg(Q(-.32, v[1] > 0 ? -.035 : .035), Q(.20, v[1] > 0 ? -.035 : .035)), 1.1, q.glint || '#cdd5de');
      return c;
    }
    if (kind === 'plate') {
      const c = d[1] < -.6 ? add(wr, [d[0] * H, d[1] * H - .12 * H]) : add(wr, [d[0] * .45 * H, -.16 * H]);   // hands up: balanced on the fingertips
      P.shape([ell(c[0], c[1], .95 * H, .2 * H, 0)], PROP_WHITE, 1); P.line(ell(c[0], c[1] - .02 * H, .62 * H, .12 * H, 0), .7);
      return c;
    }
    const PW = ch.propCol || PROP_WHITE;   // Ep01: Future Sam's tea things are lavender pale
    if (kind === 'teacup') {
      const c = L(.66, 0), w = .62 * H, hh = .48 * H, s = d[0] >= 0 ? -1 : 1;
      g.save(); g.translate(c[0], c[1]); g.rotate((q.cupTilt || 0) * D2R);
      P.line(ell(s * w * .56, -hh * .04, .15 * H, .16 * H, 0), 3.4); P.line(ell(s * w * .56, -hh * .04, .15 * H, .16 * H, 0), 1.4, PW);
      P.shape([blob([[-w / 2, -hh / 2, 1], [w / 2, -hh / 2, 1], [w * .4, hh / 2, 1], [-w * .4, hh / 2, 1]])], PW, 1);
      P.shape([ell(0, -hh / 2, w / 2, .07 * H, 0)], '#b07a4f', .6);
      g.restore();
      return add(c, rot([0, -hh / 2], (q.cupTilt || 0) * D2R));
    }
    if (kind === 'teapot') {
      const sx = q.spout === -1 ? -1 : 1, tl = (q.potTilt || 0) * D2R, c = add(fc, rot([.86 * H * sx, 0], -tl * sx));
      g.save(); g.translate(fc[0], fc[1]); g.scale(sx, 1); g.rotate(tl); g.translate(.86 * H, 0);
      const hd = curve([[-.50 * H, -.26 * H], [-.86 * H, -.22 * H], [-.90 * H, .10 * H], [-.52 * H, .20 * H]]);
      P.line(hd, 3.6); P.line(hd, 1.6, PW);
      P.shape([blob([[.40 * H, -.05 * H], [.78 * H, -.30 * H], [.98 * H, -.48 * H, 1], [1.04 * H, -.40 * H], [.88 * H, -.16 * H], [.48 * H, .22 * H]])], PW, 1);
      P.shape([ell(0, 0, .60 * H, .47 * H, 0)], PW, 1);
      P.shape([blob([[-.30 * H, -.40 * H, 1], [.30 * H, -.40 * H, 1], [.22 * H, -.52 * H], [-.22 * H, -.52 * H]]), circ(0, -.60 * H, .09 * H)], PW, 1);
      P.line(curve([[-.56 * H, .08 * H], [0, .16 * H], [.56 * H, .08 * H]]), .7);
      g.restore();
      const tip = rot([(.86 + 1.02) * H, -.45 * H], tl);
      return add(fc, [tip[0] * sx, tip[1]]);
    }
    return fc;
  }

  // ------------------------------------------------------------------ the figure
  function parseAbsent(a) {
    if (!a) return null; if (a === true || a === 'all') return true;
    // everything except some parts: 'allButMouth', 'allBut:mouth', { except: ['mouth'] }
    if (isObj(a) && a.except) { const ex = new Set([].concat(a.except)); return { has: q => !ex.has(q), except: true }; }
    if (typeof a === 'string' && /^allbut/i.test(a)) {
      const ex = new Set(a.replace(/^allbut[: ]*/i, '').split(/[ ,+]+/).filter(Boolean).map(k => k.toLowerCase()));
      return { has: q => !ex.has(q), except: true };
    }
    const AL = { legs: ['legB', 'legF', 'hips', 'shoeB', 'shoeF'], arms: ['armB', 'armF'], hand: ['handF'], hands: ['handB', 'handF'], shoes: ['shoeB', 'shoeF'],
      body: ['torso', 'neck', 'armB', 'armF', 'legB', 'legF', 'hips', 'handB', 'handF', 'collar', 'hood'], head: ['head', 'hair', 'face', 'hat', 'mouth'], top: ['torso', 'collar', 'hood'] };
    const s = new Set(); (Array.isArray(a) ? a : String(a).split(/[ ,]+/)).forEach(k => (AL[k] || [k]).forEach(x => s.add(x)));
    return s;
  }
  // ---- v2 timing: an exposure sheet at 24 fps. A key with `ones: n` is a drawing on 1s, shown n frames (default 1);
  //      every other key is on 2s and shows 2 x fr frames (fr = 12 fps drawings, as before).
  function hasOnes(def) { if (def._ones == null) def._ones = def.keys.some(k => k.ones); return def._ones; }
  function exposureOf(def) {
    return def.keys.map((k, i) => ({ drawing: i, frames: k.ones ? (k.ones === true ? 1 : k.ones) : (k.fr || def.hold || 1) * 2, ones: !!k.ones, hold: !!k.settle }));
  }
  function drawingAt(def, t, offset) {
    const ex = exposureOf(def), tot = ex.reduce((a, e) => a + e.frames, 0);
    const f0 = Math.floor(t * 24 + 1e-6) + (offset || 0) * 2;
    let f = def.loop === false ? clamp(f0, 0, tot - 1) : ((f0 % tot) + tot) % tot, i = 0;
    while (i < ex.length - 1 && f >= ex[i].frames) { f -= ex[i].frames; i++; }
    return { drawing: i, ones: ex[i].ones, frame: f, frames: ex[i].frames, done: def.loop === false && f0 >= tot - 1, total: tot };
  }
  // ---- v2 torso stretch: longer and thinner (k > 1) or shorter and wider (k < 1), volume roughly kept
  function stretchCh(ch, k) {
    const w = 1 / Math.sqrt(k), b = ch.body, nb = {};
    for (const key in b) nb[key] = typeof b[key] === 'number' ? b[key] * w : b[key];
    return Object.assign({}, ch, { body: nb, shW: ch.shW * w, hipW: ch.hipW * w });
  }
  // ---- v2 follow-through. On poses with `follow: true` (or opts.follow), a character with a `cloth` spec gets
  //      overlapping action computed from the two drawings before this one in the pose: cloth lags behind the move
  //      (-k1 x the last step), then overshoots one drawing after it stops (+k2 x the step before), then settles.
  //      Hem / coat tails follow the pelvis, sleeves the wrists, trouser flaps the ankles, the kepi the head.
  function followOf(def, pk, ch0, pn, o, p, S, env) {
    const on = o.follow != null ? !!o.follow : !!def.follow;
    if (!on || !ch0.cloth || !def.keys || def.keys.length < 2 || p.settle) return null;   // a settle drawing has come to rest
    const n = def.keys.length, i = pk.i, cl = ch0.cloth;
    // the drawing k before this one: wraps on a loop; before drawing 0 of a one-shot, the end of def.after (the
    // pose that plays first, e.g. retreat_v2 after reach_v2), else drawing 0 itself
    const back = k => {
      const j = i - k;
      if (def.loop !== false) return { d: def, j: ((j % n) + n) % n, pn };
      if (j >= 0) return { d: def, j, pn };
      const d2 = def.after && POSES[def.after];
      return d2 ? { d: d2, j: Math.max(0, d2.keys.length + j), pn: def.after } : { d: def, j: 0, pn };
    };
    const res = r => { let q = ch0.over && ch0.over[r.pn] ? merge(r.d.keys[r.j], ch0.over[r.pn]) : r.d.keys[r.j]; if (o.mod) q = merge(q, o.mod); if (r.d.tired && o.tired) q = tiredKey(q, r.d.tired, +o.tired); return q; };
    const sk = q => { const c2 = q.tst ? stretchCh(ch0, q.tst) : ch0; return { S: skeleton(c2, q.tst ? Object.assign({}, q, { tsy: (q.tsy || 1) * q.tst }) : q, env), q }; };
    const A = { S, q: p }, B = sk(res(back(1))), C = sk(res(back(2)));
    const lift = (X, v) => [v[0], v[1] - (X.q.air || 0) * X.S.L];          // the jump height counts as motion
    const fk = p.fol != null ? p.fol : 1, k1 = .75 * fk, k2 = .5 * fk;   // rev 2: a key's fol scales its follow-through (a travelling drawing)
    const lagOf = (get, gain, max) => {
      const a = get(A), b = get(B), c = get(C);
      const v1 = sub(a, b), v2 = sub(b, c);
      let l = add(mul(v1, -k1 * gain), mul(v2, k2 * gain));
      const m = len(l); if (m > max) l = mul(l, max / m);
      return l;
    };
    const fol = {};
    const hm = lagOf(X => lift(X, X.S.root), cl.hem || 1, S.T * .32);
    fol.hem = [hm[0], clamp(hm[1], -S.T * .12, S.T * .12)];   // cloth swings far sideways, rides up or down only a little
    fol.arms = { B: lagOf(X => lift(X, X.S.aB.el), cl.sleeve || 1, ch0.armW.up * .8), F: lagOf(X => lift(X, X.S.aF.el), cl.sleeve || 1, ch0.armW.up * .8) };
    fol.legs = { B: lagOf(X => lift(X, X.S.lB.ank), cl.flap || 1, ch0.legW.ankle * 1.1), F: lagOf(X => lift(X, X.S.lF.ank), cl.flap || 1, ch0.legW.ankle * 1.1) };
    if (cl.hat) {
      // the hat trails the head's turn and drifts up off it when the head drops fast (lands back a drawing later)
      const ang = X => X.S.headAng, a1 = ang(A) - ang(B), a2 = ang(B) - ang(C);
      const hb = lagOf(X => lift(X, X.S.headBase), 1, ch0.head * .5);
      fol.hat = clamp(((-a1 * .5 + a2 * .3) / D2R + hb[0] / ch0.head * 12) * cl.hat, -10, 10);
      fol.hatLift = clamp(-hb[1] * cl.hat * .8, -ch0.head * .04, ch0.head * .22);
    }
    return fol;
  }
  // Ep01 §11: a pose with def.tired {lean, head, drop, shrug} (per unit) takes opts.tired (0, 1, 2 ...): each unit leans the
  // body on by lean deg, drops the head by head deg and the hips by drop leg, and adds shrug; aimed hands stay where they are
  function tiredKey(q, t, k) {
    if (!k) return q;
    const rt = q.root || [0, -.97];
    return Object.assign({}, q, { lean: (q.lean || 0) + (t.lean || 0) * k, shrug: (q.shrug || 0) + (t.shrug || 0) * k,
      head: Object.assign({}, q.head, { tilt: ((q.head || {}).tilt || 0) + (t.head || 0) * k }), root: [rt[0], rt[1] + (t.drop || 0) * k] });
  }
  function pickKey(def, o) {
    const n = def.keys.length; let i;
    if (o.drawing != null) i = ((o.drawing % n) + n) % n;
    else if (o.phase != null) i = Math.floor((((o.phase % 1) + 1) % 1) * n) % n;
    else if (o.t != null && hasOnes(def)) {
      // v2 ones-aware poses run on the 24 fps clock: a key on 1s shows for `ones` frames, the rest for 2 x fr
      const r = drawingAt(def, o.t, o.offset); i = r.drawing;
    } else if (o.t != null) {
      const fr = Math.floor(o.t * 12 + 1e-6) + (o.offset || 0);
      const durs = def.keys.map(k => k.fr || def.hold || 1), tot = durs.reduce((a, b) => a + b, 0);
      let f = def.loop === false ? Math.min(fr, tot - 1) : ((fr % tot) + tot) % tot; i = 0;
      while (i < n - 1 && f >= durs[i]) { f -= durs[i]; i++; }
    } else i = def.hero || 0;
    return { key: def.keys[i], i, n };
  }
  // 0 = profile/three-quarter head, 1 = to camera, anything between = the one smear drawing
  function headView(S, o) {
    if (o.view === 'back') return 0;
    if (o.look != null) return o.look === 'smear' ? .5 : (+o.look || 0);
    return (S.p.head || {}).front || 0;
  }

  function figure(g, who, o) {
    o = o || {};
    let ch = typeof who === 'string' ? CAST[who] : who;
    if (!ch) throw new Error('POPP: unknown character ' + who);
    if (ch.dog) return dogFigure(g, ch, o);
    const def = POSES[o.pose || 'stand'] || POSES.stand;
    const pk = pickKey(def, o);
    const pn = POSES[o.pose] ? o.pose : 'stand';
    let p = ch.over && ch.over[pn] ? merge(pk.key, ch.over[pn]) : pk.key;
    if (o.mod) p = merge(p, o.mod);
    if (def.tired && o.tired) p = tiredKey(p, def.tired, +o.tired);
    // Ep01: opts.view 'front' | 'back' (or a pose key's view) squares the body to camera; opts.shoes picks a shoe state
    const view = o.view || p.view || null;
    if (view === 'front' || view === 'back') { p = merge(p, { turn: 0 }); o = Object.assign({}, o, { view }, view === 'front' && o.look == null ? { look: 1 } : {}); }
    if (typeof o.feet === 'string' && !o.shoes) o = Object.assign({}, o, { shoes: o.feet });   // v2: feet:'socks' = shoes:'socks'
    if ((o.shoes && ch.shoeStates && ch.shoeStates[o.shoes]) || o.scuff != null) {
      const st = (o.shoes && ch.shoeStates && ch.shoeStates[o.shoes]) || ch.shoes;
      ch = Object.assign({}, ch, { shoes: Object.assign({}, st, o.scuff != null ? { scuff: o.scuff } : {}) });
    }
    const ch0 = ch;
    // v2 tst: torso stretch (>1) or squash (<1), volume kept: longer and thinner, or shorter and wider
    if (p.tst) { ch = stretchCh(ch, p.tst); p = Object.assign({}, p, { tsy: (p.tsy || 1) * p.tst }); }
    const scale = o.scale == null ? 1 : o.scale;
    let facing = (o.facing || 1) < 0 ? -1 : 1, ox = o.x || 0, oy = o.y || 0;
    const fr = o.t != null ? Math.floor(o.t * 12 + 1e-6) + (o.offset || 0) : 0;
    const expr = o.expr || p.expr || ch.expr || 'neutral';
    const blink = o.t != null && ((fr + ch.seed * 7) % 43 === 0);
    // scene geometry, in the figure's own units
    const env = {};
    if (o.carryK) env.carryK = o.carryK;
    if (p.seat) {
      // seat: a height in px above y, or a seat-top anchor {x, y, floor?, facing?} (e.g. a POPW dining seat):
      // then the pelvis sits on (x, y), the feet go to the floor and dangle if they cannot reach it
      const st = o.seat;
      if (isObj(st)) {
        if (o.facing == null && st.facing) facing = st.facing < 0 ? -1 : 1;
        if (o.y == null) oy = st.floor != null ? st.floor : st.y + (ch.leg * .48 + ch.ankle - ch.legW.thigh * .5) * scale;
        if (o.x == null) ox = st.x + .06 * ch.leg * scale * facing;
        env.seatH = (oy - st.y) / scale;
      } else env.seatH = typeof st === 'number' ? st / scale : ch.leg * .48 + ch.ankle - ch.legW.thigh * .5;
      // table: { top: canvas y of the top } | { h: height px above y } | a POPW table anchor { y: front edge, back };
      //        dx = px from the seat point to where the forearms start
      const tb = o.table || {};
      const top = tb.top != null ? tb.top : tb.back != null ? tb.back + (tb.y - tb.back) * .45 : null;
      env.tableH = top != null ? (oy - top) / scale : tb.h != null ? tb.h / scale : env.seatH + ch.torso * .5 + 12;
      env.tableBack = tb.back != null ? (oy - tb.back) / scale : env.tableH + 4;   // where the 'table' layer's clip starts
      env.tableX = tb.dx != null ? tb.dx / scale : (tb.back != null ? ch.leg * .04 : ch.leg * .3);
      // depth: x foreshortening of thighs and table reach. A POPW far-side table (it has .back) runs toward camera.
      env.depth = tb.depth != null ? tb.depth : o.depth != null ? o.depth : tb.back != null ? .5 : 1;
    } else if (def.seatStand && isObj(o.seat) && o.x == null && o.y == null) {
      // Ep01 §15: a pose that gets up from a seat (cloud_stand): its standing keys stand ON the seat-top anchor
      if (o.facing == null && o.seat.facing) facing = o.seat.facing < 0 ? -1 : 1;
      ox = o.seat.x + .06 * ch.leg * scale * facing; oy = o.seat.y;
    }
    // Ep01 full production: a front-facing Sam (front head, the smear head or view 'front') keeps both upper sleeves on the
    // front layer at the vest's shoulder line. env.fsl: a hanging arm marked z 'back' (hand at or below the waist, no
    // at/ft/tb/k target) hangs its upper arm at the side of the vest, the elbow at the edge, and drawPerson repaints that
    // upper sleeve over the vest; the forearm and hand stay behind. opts.frontSleeves false = the pilot revision 2 drawing.
    const hv0 = o.view === 'back' ? 0 : o.look != null ? (o.look === 'smear' ? .5 : (+o.look || 0)) : ((p.head || {}).front || 0);
    if (ch.ep && (ch.top || {}).type === 'vest' && o.frontSleeves !== false && (hv0 >= .5 || view === 'front')) env.fsl = 1;
    const toLocal = c => [(c[0] - ox) / (scale * facing), (c[1] - oy) / scale];
    const M0 = g.getTransform();
    if (o.reachF) env.reachF = toLocal(o.reachF);
    if (o.reachB) env.reachB = toLocal(o.reachB);
    g.save();
    g.translate(ox, oy);
    g.scale(scale * facing, scale);
    if (p.air) g.translate(0, -p.air * ch.leg);
    if (p.sq) { const py = p.seat ? -env.seatH : 0; g.translate(0, py); g.scale(p.sq[0], p.sq[1]); g.translate(0, -py); }
    // v2 skew (deg): the whole drawing shears about the feet, top toward + (facing) or - (a smear or a recoil)
    if (p.skew) { const py = p.seat ? -env.seatH : 0; g.translate(0, py); g.transform(1, 0, -Math.tan(p.skew * D2R), 1, 0, 0); g.translate(0, -py); }
    // Ep01 §7+: aim points (opts.aimF / aimB, or a key's own ap: px at scale 1 from the mark, +x = facing, ground frame)
    // go through this drawing's air / sq / skew, so an aimed hand lands exactly where it was sent
    const apF = (p.aF || {}).at === 'aim' && p.aF.ap, apB = (p.aB || {}).at === 'aim' && p.aB.ap;
    if (o.aimF || o.aimB || apF || apB) {
      const Mi = M0.inverse().multiply(g.getTransform()).inverse(), loc = c => { const r = Mi.transformPoint(c.x != null ? new DOMPoint(c.x, c.y) : new DOMPoint(c[0], c[1])); return [r.x, r.y]; };
      const fb = a => a ? [ox + a[0] * scale * facing, oy + a[1] * scale] : null;
      const cF = o.aimF || fb(apF), cB = o.aimB || fb(apB);
      if (cF) env.aimF = loc(cF);
      if (cB) env.aimB = loc(cB);
    }
    const lw =(o.lw || 2.6 * Math.pow(scale, .6)) / scale;
    const P = new Painter(g, lw, parseAbsent(o.absent), o.absentColor, o.layer, o.absentFill);
    if (ch.tint) P.tint = mkTint(ch.tint);
    const S = skeleton(ch, p, env);
    // Ep01 §18: hero shoes (opts.shoeLaces {B, F} | a state for both | heroShoes true; a pose's def.heroShoes with its
    // keys' laces {B, F}) and the trouser hem (opts.hem | a key's hem, shoe lengths above the ankle point, a number or
    // {B, F}; seated with hero shoes it defaults to HERO.hem)
    if (ch.ep && ch.shoeStates && (o.shoeLaces != null || o.heroShoes || def.heroShoes) && o.heroShoes !== false) {
      const sl = o.shoeLaces != null ? o.shoeLaces : p.laces || 'tied', one = v => v === true || v == null ? 'tied' : v;
      S.hero = isObj(sl) ? { B: one(sl.B), F: one(sl.F) } : { B: one(sl), F: one(sl) }; S.heroT = o.t;
    }
    { const hm = o.hem != null ? o.hem : p.hem != null ? p.hem : S.hero && p.seat ? HERO.hem : null;
      if (hm != null && hm !== false) S.hem = isObj(hm) ? hm : { B: hm, F: hm }; }
    const fol = followOf(def, pk, ch0, pn, o, p, S, env);
    if (fol) S.fol = fol;
    if (view) S.view = view;
    const tclip = o.layer === 'table';
    if (tclip) { g.save(); g.beginPath(); g.rect(-1e4, env.tableH != null ? -env.tableBack : 1e4, 2e4, 2e4); g.clip(); }
    o_fork = typeof o.fork === 'function' ? o.fork : o.fork !== false; o_M0 = M0;
    o_hold = { F: o.holdF !== undefined ? o.holdF : (p.holdF || null), B: o.holdB !== undefined ? o.holdB : (p.holdB || null) };
    o_wps = o.plateS != null ? o.plateS / scale : .5 / .7254;
    if (o.extents || def.extents) P.rec = [];
    const info = drawPerson(P, g, ch, S, p, expr, Object.assign({}, o, { blink, fr }));
    P.end();
    if (tclip) g.restore();
    const M = g.getTransform();
    const tp = q => { const r = M.transformPoint(new DOMPoint(q[0], q[1])); return [r.x, r.y]; };
    const front = headView(S, o) > .01;
    const out = { head: tp(add(S.headBase, rot([0, -ch.head * 1.05], S.headAng))), face: tp(add(S.headBase, rot([ch.head * .3, -ch.head * .5], S.headAng))),
      handB: tp(info.handB || S.aB.wr), handF: tp(info.handF || S.aF.wr), footB: tp(S.lB.ank), footF: tp(S.lF.ank), hip: tp(S.root), chest: tp(S.chest), drawing: pk.i, drawings: pk.n };
    out.mouth = tp(front ? add(S.headBase, rot([-.02 * ch.head, -.18 * ch.head], S.headAng * .6)) : S.hp(.32, -.18));
    if (P.extra.fork) {
      // fork: the tip; forkGrip: where the fist closes; forkRot: POPW.fork's rot (0 = tines up, clockwise);
      // forkScale: the s for POPW.fork(g, grip.x, grip.y, s, {rot}) so its tip lands on info.fork
      out.fork = tp(P.extra.fork); out.forkGrip = tp(P.extra.forkGrip);
      const dx = out.fork[0] - out.forkGrip[0], dy = out.fork[1] - out.forkGrip[1];
      out.forkRot = Math.atan2(dx, -dy); out.forkLen = Math.hypot(dx, dy); out.forkScale = out.forkLen / 96;
    }
    if (p.seat) { out.seat = tp([S.root[0], -env.seatH]); out.table = tp([env.tableX, -env.tableH]); }
    if (P.extra.propF) out.propF = tp(P.extra.propF);
    if (P.extra.propB) out.propB = tp(P.extra.propB);
    for (const sd of ['F', 'B']) if (out['prop' + sd]) {   // Ep01 §14: the tea things by name (teapot: its spout tip; teacup: its rim's centre)
      if (o_hold[sd] === 'teapot') out.spout = out['prop' + sd]; else if (o_hold[sd] === 'teacup') out.cupRim = out['prop' + sd]; }
    if (p.seat) {   // Ep01 §12: the lap, the top of the near thigh's trouser line a little past its middle (a lap stack's base)
      const Lg = S.lF, t = norm(sub(Lg.knee, Lg.hip)), hw = ((ch.bottom || {}).w ? ch.bottom.w[0] : ch.legW.thigh * 1.2) * .5;
      out.lap = tp(add(lerp2(Lg.hip, Lg.knee, .55), [t[1] * hw, -t[0] * hw]));
    }
    for (const sd of ['F', 'B']) { const q = p['a' + sd]; if (q && q.po && info['hand' + sd]) { out.pairHeld = tp(add(info['hand' + sd], q.po)); break; } }   // Ep01 §18 (lift_v2)
    if (S.hero) for (const sd of ['B', 'F']) if (S.hero['a' + sd]) { const a = S.hero['a' + sd], r = {}; for (const n in a) r[n] = tp(a[n]); out['shoe' + sd] = r; }   // Ep01 §18: hero shoes' anchors
    if (S.carry) { out.carry = tp(S.carry); out.carryScale = scale * (o.carryK || 1); out.carryFlip = facing < 0; }   // Ep01 §7
    if (V2_NAMES.includes(pn) || o.tips) for (const sd of ['F', 'B']) if (P.extra['tip' + sd]) out['tip' + sd] = tp(P.extra['tip' + sd]);   // v2: a pointing fingertip (finger_push)
    if (ch.ep) {   // Ep01 cast: toe tips (for World's shoe props and the scuff) and the hat top
      const toe = Lg => tp(add(Lg.ank, rot([.74 * ch.shoe, ch.ankle - .05 * ch.shoe], Lg.a)));
      out.toeB = toe(S.lB); out.toeF = toe(S.lF); out.view = view || 'side';
      if (ch.hat) out.hatTop = tp(add(S.headBase, rot([0, -ch.head * 1.55], S.headAng)));
    }
    out.top = out.head[1];
    if (P.rec && g.canvas) out.extents = bodyExtents(P.rec, { hip: tp(S.root)[1], shoulder: tp(S.aF.sh)[1] }, g.canvas.width);
    if (S.fol) out.follow = S.fol;   // v2: the follow-through this drawing got (local px / deg)
    if (ch.id === 'sam' && ch.ep && (o.pair || p.feet)) {   // v2: the waiting pair's marks (each shoe's ground point under the ankle) and where he stands after shoe_on_v3
      const Lq = ch.leg;
      out.pairMarks = { B: tp([SAM_PAIR.B[0] * Lq, SAM_PAIR.B[1] * Lq]), F: tp([SAM_PAIR.F[0] * Lq, SAM_PAIR.F[1] * Lq]) };
      out.afterShoes = tp([SAM_PAIR_AFTER[0] * Lq, SAM_PAIR_AFTER[1] * Lq]);
      if (S.pairShown != null) out.pair = S.pairShown;
    }
    g.restore();
    return out;
  }

  // ------------------------------------------------------------------ person
  function drawPerson(P, g, ch, S, p, expr, o) {
    const top = ch.top || {}, bot = ch.bottom || { type: 'bare' }, acc = ch.acc || {};
    const info = {};
    const smears = o.smear === false ? [] : [].concat(p.smear || []);
    const holding = o.holding;
    if (p.burst && o.burst !== false) drawBurst(P, g, ch, S);
    // v2 feet: per-foot shoe states from the key (p.feet) and opts.feet {B, F} ('socks' | 'battered' | 'yellow' |
    // 'scuffed', or '<state>_half' = toe in, heel out); opts win. Then the waiting pair on the floor (opts.pair).
    if (ch.shoeStates) {
      const fk = Object.assign({}, p.feet || {}, o.feet && typeof o.feet === 'object' ? o.feet : {});
      for (const s of ['B', 'F']) if (fk[s]) {
        const nm = String(fk[s]), half = /_half$/.test(nm), st = ch.shoeStates[nm.replace(/_half$/, '')];
        if (st) { S.feetCh = S.feetCh || {}; S.feetCh[s] = Object.assign({}, ch, { shoes: Object.assign({}, st, half ? { half: 1 } : {}) }); }
      }
      if (o.pair && ch.id === 'sam') {
        const which = typeof o.pair === 'string' ? o.pair : (p.pair != null ? p.pair : 'BF'), L = ch.leg;
        const bat = Object.assign({}, ch, { shoes: ch.shoeStates.battered });
        P.set('prop');
        for (const s of ['B', 'F']) if (which.includes(s)) drawShoe(P, g, bat, [SAM_PAIR[s][0] * L, SAM_PAIR[s][1] * L - ch.ankle], 0, {});
        S.pairShown = which;
      }
    }
    // skateboard (legacy: no character owns a board)
    if (p.board && !o.noBoard) { P.set('prop'); drawBoard(P, g, [p.board.x * ch.leg, 0], ch.leg * .96, acc.board || PAL.lilac, acc.wheels || '#fff', 0); }
    if (p.seat && o.seat) { /* seats are drawn by the scene */ }
    // long hair & hood behind the body
    if ((ch.hair || {}).type === 'long') drawHairBack(P, g, ch, S);
    // arms behind
    const armOrder = ['aF', 'aB'];
    for (const k of armOrder) if ((p[k] || {}).z === 'back') info['hand' + k[1]] = drawArm(P, g, ch, S, k, smears, holding, true);
    // legs
    const order = p.legs === 'BF' ? ['B', 'F'] : ['F', 'B'];
    drawLegs(P, g, ch, S, p, order, smears);
    // torso
    drawTorso(P, g, ch, S, p);
    if (acc.tote && !holding) drawToteWorn(P, g, ch, S);
    // a front-facing Sam: the upper sleeves of the arms behind him, repainted over the vest at its shoulder line
    if (S.fsl) for (const k of armOrder) if (S.fsl[k[1]] && (p[k] || {}).z === 'back') drawUpperSleeve(P, g, ch, S, k);
    // neck + head
    drawNeckHead(P, g, ch, S, expr, o);
    if (top.type === 'puffer' && top.collar) drawPufferCollar(P, g, ch, S);
    // arms in front
    for (const k of armOrder) if ((p[k] || {}).z !== 'back') info['hand' + k[1]] = drawArm(P, g, ch, S, k, smears, holding, false);
    return info;
  }

  // the "pop": a ring of white strokes around the figure
  function drawBurst(P, g, ch, S) {
    P.set('fx');
    const c = lerp2(S.root, S.headBase, .55), R = (S.T + ch.head + ch.neck) * .78, rnd = mulberry32(ch.seed * 13 + 5);
    for (let i = 0; i < 14; i++) {
      const a = -Math.PI * .5 + (i / 13 - .5) * Math.PI * 1.7 + (rnd() - .5) * .12;
      const r0 = R * (.86 + rnd() * .1), r1 = r0 + R * (.16 + (i % 2) * .14);
      P.line(seg(add(c, [Math.cos(a) * r0, Math.sin(a) * r0]), add(c, [Math.cos(a) * r1, Math.sin(a) * r1])), 1.8, '#ffffff');
    }
  }
  function drawHairBack(P, g, ch, S) {
    const h = ch.head;
    g.save(); g.translate(S.headBase[0], S.headBase[1]); g.rotate(S.headAng);
    P.set('hair', true);
    P.ink(blob(S_([[-.10, -.6], [-.34, -.96], [-.64, -.80], [-.70, -.2], [-.66, .6], [-.80, 1.5], [-.56, 2.1], [-.30, 1.86], [-.30, 1.0], [-.16, .3]], h)));
    g.restore();
  }

  // ------------------------------------------------------------------ legs + bottoms + shoes
  function drawLegs(P, g, ch, S, p, order, smears) {
    const bot = ch.bottom || { type: 'bare' }, type = bot.type, ch0 = ch;
    const lwf = legWF(ch);
    const wide = type === 'wide';
    const crop = wide ? (bot.crop || 0) : 0;
    const lc = bot.lines || INK;                                   // detail lines on dark trousers are white
    const tw = bot.w ? wkeys([[0, bot.w[0]], [.5, bot.w[1]], [.88, bot.w[2]], [1, bot.w[2] * 1.02]]) : null;
    const nd = {};
    for (const s of order) {
      const Lg = S['l' + s], q = Lg.q || {};
      nd[s] = noodle(Lg.hip, Lg.knee, Lg.ank, q.r == null ? (wide ? .5 : .78) : q.r, q.c || 0);
    }
    const far = order[0], near = order[1];
    const farKnee = S['l' + far].knee, nearKnee = S['l' + near].knee;
    // pelvis / seat of trousers or shorts
    let pelvis = null;
    if (wide || type === 'shorts' || type === 'tights') {
      const b = ch.body, e = wide ? 10 : type === 'shorts' ? 10 : 2;
      pelvis = blob(torsoPts(S, [[-.24, b.hip + e - 6], [-.06, b.hip + e], [.08, b.hip + e - 1], [.17, b.waist + e, 1]], ch));
    }
    const legCol = type === 'tights' ? (bot.color || INK) : ch.skin;
    const socks = s => {
      if (!ch.socks) return;
      const so = skin(nd[s], u => lwf(u) * 1.12, 1 - ch.socks.h, 1, 'flat', 'round');
      P.shape([so.path], ch.socks.color, 0);
      P.line(across(so, .02, 0), .9);
      if (ch.socks.stripe) P.line(across(so, .22, 0), 2.2, ch.socks.stripe);
    };
    const shoe = s => { const Lg = S['l' + s], ch = (S.feetCh && S.feetCh[s]) || ch0; P.set('shoe' + s); if (S.view) drawShoeEnd(P, g, ch, Lg.ank, Lg.ank[0] < S.root[0] ? -1 : 1, S.view); else if ((ch.shoes || {}).type === 'welly') drawWelly(P, g, ch, nd[s], Lg); else { const hr = drawShoe(P, g, s === 'B' && ch.shoes && ch.shoes.scuff ? Object.assign({}, ch, { shoes: Object.assign({}, ch.shoes, { scuff: 0 }) }) : ch, Lg.ank, Lg.a, Object.assign(sockFoot(s) ? { shin: mul(nAt(nd[s], 1).t, -1), wa: ch.legW.ankle * .56 } : {}, S.hero && S.hero[s] ? { hero: S.hero[s], t: S.heroT } : {})); if (hr) S.hero['a' + s] = hr; } };   // Ep01: the scuff is on leg F's toe only; v2: per-foot states
    // Ep01 §18: a hem lifted over a shoe (opts.hem, in shoe lengths above the ankle point) shows the sock between it and
    // the shoe's collar: a tube centred on the hero shoe's collar at the bottom and on the shin at the top, a few ribs
    function hemSock(s) {
      const Lg = S['l' + s], k = ch0.shoe, sk0 = (ch0.shoeStates && ch0.shoeStates.socks) || { color: (ch0.socks || {}).color || '#cfc8bc' };
      const col = sk0.color, shd = sk0.shade || shade(col, -.14), u = norm(sub(Lg.knee, Lg.ank)), fx = rot([1, 0], Lg.a || 0);
      let px = [-u[1], u[0]]; if (dot(px, fx) < 0) px = mul(px, -1);
      const b0 = add(Lg.ank, rot([-.072 * k, -.10 * k], Lg.a || 0)), t0 = add(add(Lg.ank, mul(u, (S.hem[s] + .06) * k)), mul(px, -.02 * k));
      const hb = .19 * k, ht = .17 * k, P4 = [add(b0, mul(fx, -hb)), add(t0, mul(px, -ht)), add(t0, mul(px, ht)), add(b0, mul(fx, hb))];
      P.set('leg' + s); P.shape([poly(P4, true)], col, 1);
      for (const t of [-.5, 0, .5]) P.line(seg(add(lerp2(P4[0], P4[3], .5 + t * .5), mul(u, .04 * k)), lerp2(P4[1], P4[2], .5 + t * .5)), .55, shd);
    }
    // a socked foot: the trouser hem rides .06 shoe above the ankle point so the sock's ribbed cuff shows (Ep01 full production)
    function sockFoot(s) { const c = (S.feetCh && S.feetCh[s]) || ch0; return !!(c.shoes && c.shoes.type === 'sock'); }
    for (const s of order) {
      const isNear = s === near, Lg = S['l' + s], part = 'leg' + s;
      const other = isNear ? farKnee : nearKnee;
      const sm = smears.find(z => z.limb === 'l' + s);
      if (sm && !P.skip) drawLimbSmear(P, g, ch, S, 'l' + s, sm, wide ? bot.color : legCol, wide ? bot.w[2] * .8 : ch.legW.ankle * 2.2);
      if (wide) {
        if (crop) { P.set(part); P.shape([skin(nd[s], lwf, .45, 1, 'flat', 'round').path], ch.skin, 0); socks(s); }
        if (S.hem && S.hem[s] != null && !S.view && !crop && !sockFoot(s)) hemSock(s);   // Ep01 §18: the sock under a lifted hem
        if (S.view !== 'front') shoe(s); // trousers fall over the shoe
        P.set(part);
        const lgl = S.fol && S.fol.legs ? S.fol.legs[s] : null;   // v2: the trouser leg's hem flaps a drawing behind
        const sk = skin(lgl ? lagNoodle(nd[s], lgl, .5, 1) : nd[s], tw, 0, crop || 1, 'round', 'flat', crop ? 0 : S.hem && S.hem[s] != null && !S.view ? -S.hem[s] * ch.shoe : sockFoot(s) && !S.view ? -.06 * ch.shoe : ch.ankle * .72);
        P.shape(isNear && pelvis ? [sk.path, pelvis] : [sk.path], bot.color, 0);
        const side = sideToward(sk, other), opp = side === 'L' ? 'R' : 'L';
        if (isNear) P.line(edge(sk, side, .16, .97, 0), 1, lc);
        const cr = edge(sk, opp, .58, .9, bot.w[1] * .36); if (cr) P.line(cr, .9, lc);
        if (bot.gather) {
          const cb = skin(nd[s], () => ch.legW.ankle * 2.3, crop - .07, crop, 'flat', 'flat');
          P.shape([cb.path], bot.color, 0); P.line(across(cb, 0, 0), .9, lc);
        } else if (bot.cuff) P.line(across(sk, crop ? .94 : .90, 3), 1, lc);
        else P.line(across(sk, .985, 2), .9, lc);
        if (bot.stripe) { const e1 = bot.gather ? .88 : .97; P.line(edge(sk, opp, .05, e1, 6), 1.7, bot.stripe); P.line(edge(sk, opp, .05, e1, 12), 1.7, bot.stripe); }
        if (nd[s].bend > .45 && !bot.spotless) { const kn = nAt(nd[s], .5); const n = perp(kn.t); const sgn = dot(n, sub(nd[s].K, lerp2(nd[s].S, nd[s].E, .5))) > 0 ? -1 : 1;
          for (let i = 0; i < 2; i++) { const c = add(kn.p, mul(n, sgn * bot.w[1] * (.12 + i * .16))); P.line(curve([add(c, mul(kn.t, -10)), add(c, mul(n, sgn * 4)), add(c, mul(kn.t, 10))]), .9, lc); } }
        if (bot.shine) P.hl(edge(sk, opp, .22, .34, 7), 1.3);
        if (S.view === 'front') shoe(s);
      } else {
        P.set(part);
        const sk = skin(nd[s], lwf, 0, 1, 'round', 'round');
        P.shape(isNear && pelvis ? [sk.path, pelvis] : [sk.path], legCol, 0);
        const side = sideToward(sk, other);
        if (isNear) P.line(edge(sk, side, .04, .42, 0), 1);
        if (bot.shine || type === 'bare' || type === 'shorts' || type === 'skirt') { const opp = side === 'L' ? 'R' : 'L'; P.hl(edge(sk, opp, .62, .74, ch.legW.calf * .22), 1.2); P.hl(edge(sk, opp, .16, .24, ch.legW.thigh * .2), 1.2); }
        if (type === 'tights') { const opp = side === 'L' ? 'R' : 'L'; P.hl(edge(sk, opp, .58, .70, ch.legW.calf * .2), 1.1, 'rgba(255,255,255,.55)'); }
        socks(s);
        if (type === 'shorts') {
          P.set('hips');
          const sw = wkeys([[0, bot.w], [1, bot.w * 1.06]]);
          const sh = skin(nd[s], sw, 0, bot.len, 'round', 'flat');
          P.shape(isNear && pelvis ? [sh.path, pelvis] : [sh.path], bot.color, 0);
          P.line(across(sh, .97, 2), .9);
          if (bot.stripe) P.line(edge(sh, sideToward(sh, other) === 'L' ? 'R' : 'L', .1, .9, 5), 2.2, bot.stripe);
          if (isNear) P.line(edge(sh, sideToward(sh, other), .3, .95, 0), 1);
        }
        shoe(s);
      }
    }
    if (type === 'skirt') drawSkirt(P, ch, S, nd, order, bot);
    // waistband, pocket, belt
    if (wide || type === 'shorts') {
      P.set('hips');
      const b = ch.body, e = 10;
      P.line(curve([atS(S, .15, -(b.waist + e) * (1 - .38 * S.turn)), atS(S, .13, 0), atS(S, .15, (b.waist + e) * (1 - .2 * S.turn))]), .9, lc);
      if (bot.belt) P.line(curve([atS(S, .12, -(b.waist + e) * (1 - .38 * S.turn)), atS(S, .10, 0), atS(S, .12, (b.waist + e) * (1 - .2 * S.turn))]), 3, bot.belt);
      const pw = (b.hip + e) * (1 - .2 * S.turn);
      P.line(curve([atS(S, .12, pw * .5), atS(S, .0, pw * .72), atS(S, -.06, pw * .98)]), .9, lc);
    }
  }
  function convexHull(pts) {
    const Q = pts.map(q => [q[0], q[1]]).sort((a, b) => a[0] - b[0] || a[1] - b[1]);
    const cr = (o, a, b) => (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]);
    const lo = [], up = [];
    for (const q of Q) { while (lo.length >= 2 && cr(lo[lo.length - 2], lo[lo.length - 1], q) <= 0) lo.pop(); lo.push(q); }
    for (let i = Q.length - 1; i >= 0; i--) { const q = Q[i]; while (up.length >= 2 && cr(up[up.length - 2], up[up.length - 1], q) <= 0) up.pop(); up.push(q); }
    up.pop(); lo.pop();
    const h = lo.concat(up), out = [];
    for (const q of h) if (!out.length || dist(out[out.length - 1], q) > 7) out.push(q);
    return out;
  }
  // an A-line skirt: the hull of the waist, hips and both thighs down to the hem (works standing and seated)
  function drawSkirt(P, ch, S, nd, order, bot) {
    P.set('hips');
    const b = ch.body, hem = bot.hem || .55, pts = [], kB = 1 - .38 * S.turn, kF = 1 - .2 * S.turn;
    for (const s of order) { const sk = skin(nd[s], wkeys([[0, ch.legW.thigh + 22], [hem, ch.legW.thigh + 40]]), 0, hem, 'flat', 'flat'); pts.push(...sk.L, ...sk.R); }
    pts.push(atS(S, .26, -(b.waist + 2) * kB), atS(S, .26, (b.waist + 2) * kF), atS(S, .02, -(b.hip + 8) * kB), atS(S, .02, (b.hip + 8) * kF));
    const sp = blob(convexHull(pts), null, .5);
    P.shape(sp, bot.color, 0);
    for (const s of order) { const e = nAt(nd[s], hem * .92).p; P.line(curve([lerp2(S.root, e, .5), lerp2(S.root, e, .88)]), .9); }
  }
  // a wellington boot: shaft over the shin and the foot as one shape, tread sole
  function drawWelly(P, g, ch, nd, Lg) {
    const sh = ch.shoes, k = ch.shoe, G = ch.ankle, u0 = 1 - (sh.h || .4);
    const shaft = skin(nd, wkeys([[u0, ch.legW.calf * 1.6], [1, ch.legW.ankle * 2.3]]), u0, 1, 'flat', 'flat');
    const m = new DOMMatrix().translate(Lg.ank[0], Lg.ank[1]).rotate(Lg.a / D2R);
    const foot = new Path2D(); foot.addPath(blob([[-.30 * k, G, 1], [-.32 * k, -.06 * k], [-.20 * k, -.22 * k], [.14 * k, -.20 * k], [.46 * k, G - .27 * k], [.70 * k, G - .17 * k], [.76 * k, G, 1]]), m);
    P.shape([shaft.path, foot], sh.color, 1);
    const sole = new Path2D(); sole.addPath(blob([[-.32 * k, G - .08 * k, 1], [.76 * k, G - .08 * k, 1], [.78 * k, G, 1], [-.32 * k, G, 1]]), m);
    P.ink([sole], sh.sole || INK);
    P.line(across(shaft, 0, -4), 1); P.line(across(shaft, .14, 0), .8);
    P.hl(edge(shaft, 'L', .25, .7, 6), 1.3);
  }

  // ------------------------------------------------------------------ torso + tops
  function drawTorso(P, g, ch, S, p) {
    const b = ch.body, top = ch.top || {}, T = S.T;
    const belly = (b.belly || 0) * (.4 + .6 * S.turn), bust = (b.bust || 0) * S.turn;
    // bare torso (shows at necklines, crop, tank)
    P.set('torso');
    const bodyRows = [[-.08, b.hip * .9], [0, b.hip], [.42, b.waist, 0, belly], [.74, b.chest, 0, bust], [.9, b.sh], [1.0, b.sh * .78], [1.06, ch.neckW * .6]];
    if (top.type !== 'puffer' && top.type !== 'hoodie') P.shape(blob(torsoPts(S, bodyRows, ch)), ch.skin, 0);
    // the neck sits under the garment's neckline
    P.set('neck');
    P.shape(capsule(S.neckBase, add(S.headBase, mul(sub(S.neckBase, S.headBase), .05)), ch.neckW * .5, ch.neckW * .46), ch.skin, 0);
    P.set('torso');
    const kF = 1 - .2 * S.turn;
    const frontX = s => atS(S, s, 0);
    if (top.type === 'crop' || top.type === 'tee') {
      const e = top.ease || 14, hem = top.type === 'crop' ? (top.hem || .44) : -.12;
      const rows = [[hem, b.waist + e - 2, 1, belly], [.6, b.chest + e - 4, 0, bust], [.82, b.chest + e], [.95, b.sh + e * .6], [1.02, b.sh * .7], [1.05, ch.neckW * .62]];
      const tp = blob(torsoPts(S, rows, ch));
      P.shape(tp, top.color, 0);
      P.line(curve([atS(S, hem + .02, -(b.waist + e) * .7), atS(S, hem - .01, 0), atS(S, hem + .02, (b.waist + e) * .7)]), .9);
      P.line(curve([atS(S, 1.0, -ch.neckW * .55), atS(S, .96, 0), atS(S, 1.0, ch.neckW * .55)]), 1);
      P.line(curve([atS(S, .7, (b.chest + e) * .35), atS(S, .6, (b.chest + e) * .42)]), .9);
      // belly button
      if (top.type === 'crop') P.line(arcP(atS(S, .3, (b.waist) * .3 * S.turn)[0], atS(S, .3, 0)[1], 2.5, 0, Math.PI), .9);
    } else if (top.type === 'tank') {
      const e = 4;
      const rows = [[-.12, b.hip + e, 1], [.38, b.waist + e], [.66, b.chest + 2], [.82, b.chest * .82], [.92, b.sh * .5], [1.02, ch.neckW * .78]];
      P.shape(blob(torsoPts(S, rows, ch)), top.color, 0);
      P.line(curve([atS(S, .95, -ch.neckW * .55), atS(S, .86, 0), atS(S, .95, ch.neckW * .55)]), .9);
      if (b.pecs) { P.line(curve([atS(S, .76, -b.chest * .55), atS(S, .66, -b.chest * .1), atS(S, .72, b.chest * .05)]), .9); P.line(curve([atS(S, .72, b.chest * .15), atS(S, .66, b.chest * .4), atS(S, .74, b.chest * .7)]), .9); }
      // armhole edges
      P.line(curve([atS(S, .92, -b.sh * .5), atS(S, .80, -b.chest * .88), atS(S, .66, -b.chest * .98)]), .9);
      P.line(curve([atS(S, .92, b.sh * .5), atS(S, .80, b.chest * .86), atS(S, .66, b.chest * .96)]), .9);
    } else if (top.type === 'shirt') {
      const e = top.ease || 16;
      const rows = [[-.14, b.hip + e, 1, belly * .9], [.2, b.waist + e, 0, belly * 1.1], [.5, b.waist + e, 0, belly], [.8, b.chest + e], [.95, b.sh + e * .5], [1.02, b.sh * .66], [1.05, ch.neckW * .62]];
      const sp = blob(torsoPts(S, rows, ch));
      P.shape(sp, top.color, 0);
      if (top.print) P.deco(gg => { gg.save(); gg.clip(sp); drawPrint(gg, S, ch, top.print); gg.restore(); });
      // button placket + collar
      const off = (b.sh) * .55 * S.turn;
      P.line(curve([atS(S, 1.0, off), atS(S, .5, off + belly * .5), atS(S, -.12, off + belly * .3)]), .9);
      for (let i = 0; i < 4; i++) { const s = .86 - i * .26; P.dot(...atS(S, s, off + 4 + belly * (s < .6 && s > 0 ? .5 : .2)), 2.6); }
      const cl = blob([atS(S, 1.06, -ch.neckW * .7), atS(S, .94, -ch.neckW * .2), atS(S, .98, -ch.neckW * 1.3)]);
      const cr = blob([atS(S, 1.06, ch.neckW * .7), atS(S, .94, ch.neckW * .3 + off), atS(S, .98, ch.neckW * 1.4)]);
      P.shape([cl, cr], top.color, 1);
      P.line(curve([atS(S, -.12, -(b.hip + e) * .9), atS(S, -.15, 0), atS(S, -.12, (b.hip + e) * .9 + belly * .6)]), .9);
    } else if (top.type === 'hoodie') {
      const e = top.ease || 40, lo = top.low || -.6;
      const rows = [[lo, b.hip + e - 6, 1], [lo + .3, b.hip + e], [.4, b.waist + e + 2], [.78, b.chest + e - 2], [.95, b.sh + e * .5], [1.04, b.sh * .9], [1.08, ch.neckW * .9]];
      const hp = blob(torsoPts(S, rows, ch));
      P.shape(hp, top.color, 0);
      // rib hem, pocket, drawstrings
      P.line(curve([atS(S, lo + .1, -(b.hip + e) * .95), atS(S, lo + .08, 0), atS(S, lo + .1, (b.hip + e) * .95)]), .9);
      const pw = (b.waist + e) * .55;
      P.line(blob([atS(S, .32, -pw), atS(S, .32, pw), atS(S, lo + .22, pw * 1.15, 1), atS(S, lo + .22, -pw * 1.15, 1)]), .9);
      P.line(seg(atS(S, 1.0, -6), atS(S, .74, -8)), 1.4, '#ffffff'); P.line(seg(atS(S, 1.0, 6), atS(S, .76, 10)), 1.4, '#ffffff');
    } else if (top.type === 'cardigan') {
      const e = top.ease || 24, lo = top.hem == null ? -.16 : top.hem;
      const rows = [[lo, b.hip + e, 1, belly * .9], [lo + .22, b.hip + e - 2, 0, belly], [.45, b.waist + e, 0, belly * 1.1], [.76, b.chest + e, 0, bust], [.94, b.sh + e * .6], [1.02, b.sh * .74], [1.05, ch.neckW * .6]];
      const cp = blob(torsoPts(S, rows, ch));
      P.shape(cp, top.color, 0);
      // the V shows what is underneath; front edge, big buttons, rib hem, patch pocket
      const off = b.sh * .5 * S.turn, vb = .5;
      const V = [atS(S, 1.045, -ch.neckW * .62), atS(S, 1.045, ch.neckW * .62 + off * .4), atS(S, vb, off + belly * .6 + bust * .4)];
      P.shape(blob([[V[0][0], V[0][1], 1], [V[1][0], V[1][1], 1], [V[2][0], V[2][1], 1]]), top.inner || PAL.cream, 0);
      P.line(curve([V[0], V[2]]), .9); P.line(curve([V[1], V[2]]), .9);
      P.line(curve([V[2], atS(S, .2, off + belly * .9), atS(S, lo + .02, off + belly * .6)]), .9);
      const nb = 3; for (let i = 0; i < nb; i++) { const sb = vb - .08 - i * (vb - .02 - lo - .12) / (nb - .5); P.shape(circ(...atS(S, sb, off + 6 + belly * .7), Math.max(3.5, b.sh * .09)), top.buttons || '#ffffff', .45); }
      const hw = b.hip + e;
      P.line(curve([atS(S, lo + .08, -hw * (1 - .38 * S.turn)), atS(S, lo + .065, 0), atS(S, lo + .08, hw * (1 - .2 * S.turn))]), .9);
      for (let i = -2; i <= 2; i++) { const x = i * hw * .32 + off * .3; P.line(seg(atS(S, lo + .015, x), atS(S, lo + .065, x)), .7); }
      if (top.pocket) { const px = off + hw * .38, pw = hw * .3; P.line(poly([atS(S, .28, px - pw * .5), atS(S, .06, px - pw * .5), atS(S, .06, px + pw * .5), atS(S, .28, px + pw * .5)]), .9); }
    } else if (top.type === 'boiler') {
      const e = top.ease || 16;
      const rows = [[-.22, b.hip + e + 4, 1], [.14, b.waist + e], [.5, b.waist + e + 2], [.8, b.chest + e, 0, bust], [.95, b.sh + e * .5], [1.02, b.sh * .66], [1.05, ch.neckW * .62]];
      const bp = blob(torsoPts(S, rows, ch));
      P.shape(bp, top.color, 0);
      const off = b.sh * .5 * S.turn, bw = b.waist + e;
      // self belt, zip, chest pocket, pointed collar
      P.shape(blob(torsoPts(S, [[.13, bw + 1, 1], [.21, bw + 1, 1]], ch)), shade(top.color, -.14), 0);
      P.line(curve([atS(S, .17, off - 2), atS(S, .10, off + 10), atS(S, .03, off + 6)]), 1.2);
      P.line(curve([atS(S, 1.0, off), atS(S, .5, off + 2), atS(S, -.2, off * .8)]), .9);
      const px = off + (b.chest + e) * .45;
      P.line(poly([atS(S, .78, px - 10), atS(S, .64, px - 10), atS(S, .64, px + 10), atS(S, .78, px + 10)], true), .9);
      if (top.pen !== false) P.line(seg(atS(S, .82, px - 3), atS(S, .70, px - 2)), 1.6, top.pen || PAL.tomato);   // Ep01: top.pen false = none
      const cl = blob([atS(S, 1.06, -ch.neckW * .7), atS(S, .92, -ch.neckW * .2), atS(S, .98, -ch.neckW * 1.4)]);
      const cr = blob([atS(S, 1.06, ch.neckW * .7), atS(S, .92, ch.neckW * .3 + off), atS(S, .98, ch.neckW * 1.5)]);
      P.shape([cl, cr], top.color, 1);
    } else if (top.type === 'jumper') {
      const e = top.ease || 30, lo = top.low || -.5;
      const rows = [[lo, b.hip + e - 4, 1], [lo + .16, b.hip + e + 2], [.4, b.waist + e + 4], [.78, b.chest + e], [.95, b.sh + e * .6], [1.03, b.sh * .78], [1.07, ch.neckW * .8]];
      const jp = blob(torsoPts(S, rows, ch));
      P.shape(jp, top.color, 0);
      // a hand-knit zigzag band, rib hem and neck, a few stitches
      if (top.band) P.deco(gg => {
        gg.save(); gg.clip(jp); gg.strokeStyle = top.band; gg.lineWidth = 7; gg.lineJoin = 'miter'; gg.lineCap = 'butt';
        gg.beginPath(); const W2 = b.chest + e + 20;
        for (let i = 0, x = -W2; x <= W2; i++, x += 13) { const q = atS(S, i % 2 ? .62 : .70, x); i ? gg.lineTo(q[0], q[1]) : gg.moveTo(q[0], q[1]); }
        gg.stroke(); gg.restore();
      });
      const hw = b.hip + e;
      P.line(curve([atS(S, lo + .1, -hw * (1 - .38 * S.turn)), atS(S, lo + .085, 0), atS(S, lo + .1, hw * (1 - .2 * S.turn))]), .9);
      for (let i = -2; i <= 2; i++) { const x = i * hw * .3; P.line(seg(atS(S, lo + .02, x), atS(S, lo + .08, x)), .7); }
      P.line(curve([atS(S, 1.02, -ch.neckW * .72), atS(S, .97, 0), atS(S, 1.02, ch.neckW * .72)]), .9);
      const rnd = mulberry32(ch.seed * 31 + 3);
      for (let i = 0; i < 5; i++) { const c = atS(S, .1 + rnd() * .4, (rnd() * 2 - 1) * (b.waist + e) * .6), d = 4; P.line(poly([[c[0] - d, c[1] - d], [c[0], c[1] + d * .6], [c[0] + d, c[1] - d]]), .7); }
    } else if (top.type === 'track') {
      const e = top.ease || 22;
      const rows = [[-.14, b.hip + e - 6, 1], [.06, b.waist + e - 2], [.5, b.waist + e], [.8, b.chest + e], [.95, b.sh + e * .6], [1.04, b.sh * .74], [1.13, ch.neckW * .8, 1]];
      const tp = blob(torsoPts(S, rows, ch));
      P.shape(tp, top.color, 0);
      const off = b.sh * .5 * S.turn, hw = b.hip + e - 6;
      P.line(curve([atS(S, 1.12, off * .6), atS(S, .5, off + 2), atS(S, -.14, off)]), 1);
      P.line(curve([atS(S, 1.04, -ch.neckW * .8), atS(S, 1.0, 0), atS(S, 1.04, ch.neckW * .8)]), .9);
      P.line(curve([atS(S, -.06, -hw * (1 - .38 * S.turn)), atS(S, -.075, 0), atS(S, -.06, hw * (1 - .2 * S.turn))]), .9);
      P.line(seg(atS(S, .14, off + hw * .3), atS(S, .02, off + hw * .5)), .9);
    } else if (top.type === 'vest') {
      // Sam: a knitted V-neck vest over a collared shirt; the shirt tails show below, the sleeves are rolled (arms)
      const e = top.ease || 18, bk = S.view === 'back', off = bk ? 0 : b.sh * .5 * S.turn, kB = 1 - .38 * S.turn, hw = b.hip + e;
      const hl = hemLag(S, -.03, (ch.cloth || {}).hem), ht = hemLag(S, -.12, ((ch.cloth || {}).hem || 1) * 1.3);   // v2 follow-through
      const sRows = [[-.12, hw - 4, 1, belly * .9], [.3, b.waist + e - 2, 0, belly], [.8, b.chest + e - 2], [.95, b.sh + e * .4], [1.02, b.sh * .66], [1.05, ch.neckW * .62]];
      if (ht) { sRows[0] = lagRow(sRows[0], ht, 1); sRows[1] = lagRow(sRows[1], ht, .3); }
      P.shape(blob(torsoPts(S, sRows, ch)), top.shirt, 0);
      if (ht) P.line(curve([atS(S, -.10 + ht.s, -(hw - 4) * .92 * kB + ht.w), atS(S, -.125 + ht.s, off * .3 + ht.w), atS(S, -.10 + ht.s, (hw - 4) * .92 * kF + belly * .5 + ht.w)]), .9);
      else P.line(curve([atS(S, -.10, -(hw - 4) * .92 * kB), atS(S, -.125, off * .3), atS(S, -.10, (hw - 4) * .92 * kF + belly * .5)]), .9);
      const lo = top.hem == null ? -.03 : top.hem;
      const rows = [[lo, hw, 1, belly * .9], [lo + .2, b.waist + e, 0, belly * 1.1], [.5, b.waist + e - 1, 0, belly], [.76, b.chest + e - 3], [.9, b.sh + e * .05], [.98, b.sh * .62], [1.01, ch.neckW * .64]];
      if (hl) { rows[0] = lagRow(rows[0], hl, 1); rows[1] = lagRow(rows[1], hl, .35); }
      P.shape(blob(torsoPts(S, rows, ch)), top.color, 0);
      const hs = hl ? hl.s : 0, hwo = hl ? hl.w : 0;
      if (hl) P.line(curve([atS(S, lo + .07 + hs * .8, -hw * kB + hwo * .8), atS(S, lo + .055 + hs * .8, off * .3 + hwo * .8), atS(S, lo + .07 + hs * .8, hw * kF + belly * .6 + hwo * .8)]), .9);
      else P.line(curve([atS(S, lo + .07, -hw * kB), atS(S, lo + .055, off * .3), atS(S, lo + .07, hw * kF + belly * .6)]), .9);
      for (let i = -2; i <= 2; i++) { const x = i * hw * .3 + off * .3; if (hl) P.line(seg(atS(S, lo + .012 + hs, x + hwo), atS(S, lo + .055 + hs * .8, x + hwo * .8)), .7); else P.line(seg(atS(S, lo + .012, x), atS(S, lo + .055, x)), .7); }
      if (!bk) {
        const vb = .58, vx = off + belly * .4;
        const V = [atS(S, 1.02, -ch.neckW * .66), atS(S, 1.02, ch.neckW * .66 + off * .4), atS(S, vb, vx)];
        P.shape(blob([[V[0][0], V[0][1], 1], [V[1][0], V[1][1], 1], [V[2][0], V[2][1], 1]]), top.shirt, 0);
        P.line(curve([V[0], V[2]]), .9); P.line(curve([V[1], V[2]]), .9);
        P.line(curve([atS(S, .99, -ch.neckW * .66 - 7), atS(S, vb - .05, vx)]), .7); P.line(curve([atS(S, .99, ch.neckW * .66 + off * .4 + 7), atS(S, vb - .05, vx)]), .7);
        P.line(seg(atS(S, 1.0, off * .5), atS(S, vb + .03, vx)), .8);
        P.dot(...atS(S, .80, off * .62 + 3), 2.4);
        const cw = ch.neckW, cl = blob([atS(S, 1.035, -cw * .62).concat(1), atS(S, .94, -cw * .12 + off * .35).concat(1), atS(S, .965, -cw * .95 + off * .1)]);
        const cr = blob([atS(S, 1.035, cw * .62 + off * .35).concat(1), atS(S, .94, cw * .22 + off * .5).concat(1), atS(S, .965, cw * 1.05 + off * .45)]);
        P.shape(S.turn > .75 ? [cr] : [cl, cr], top.shirt, 1);
      } else {
        P.shape(blob(torsoPts(S, [[.985, ch.neckW * .78, 1], [1.07, ch.neckW * .7, 1]], ch)), top.shirt, 1);
        P.line(curve([atS(S, .99, -ch.neckW * 1.1), atS(S, .965, 0), atS(S, .99, ch.neckW * 1.1)]), .9);
      }
      if (!top.spotless) { P.line(curve([atS(S, .26, off + hw * .30), atS(S, .19, off + hw * .46)]), .7); P.line(curve([atS(S, .32, -hw * .28 * kB), atS(S, .25, -hw * .44 * kB)]), .7); }
    } else if (top.type === 'blazer') {
      // the guard: a fitted uniform blazer, lapels, bow tie, two buttons (cuff braid is on the arms)
      const e = top.ease || 10, bk = S.view === 'back', off = bk ? 0 : b.sh * .5 * S.turn, hw = b.hip + e;
      const lo = top.hem == null ? -.36 : top.hem;
      const rows = [[lo, hw + 8, 1, belly + 2], [lo + .22, hw + 2, 0, belly], [.40, b.waist + e, 0, bust * .45], [.74, b.chest + e, 0, bust], [.92, b.sh + e * .6], [1.0, b.sh * .74], [1.05, ch.neckW * .62]];
      const tl = hemLag(S, lo, (ch.cloth || {}).tails);   // v2: the coat tails swing a drawing behind
      if (tl) { rows[0] = lagRow(rows[0], tl, 1); rows[1] = lagRow(rows[1], tl, .3); }
      P.shape(blob(torsoPts(S, rows, ch)), top.color, 0);
      if (!bk) {
        const vb = .52, vx = off + bust * .55;
        const V = [atS(S, 1.045, -ch.neckW * .6), atS(S, 1.045, ch.neckW * .6 + off * .4), atS(S, vb, vx)];
        P.shape(blob([[V[0][0], V[0][1], 1], [V[1][0], V[1][1], 1], [V[2][0], V[2][1], 1]]), top.shirt || PROP_WHITE, 0);
        const bx = off * .45 + bust * .25, bw = ch.neckW * .5;
        const by = .93;
        P.ink([blob([atS(S, by, bx).concat(1), atS(S, by + .045, bx - bw).concat(1), atS(S, by - .045, bx - bw).concat(1)]), blob([atS(S, by, bx).concat(1), atS(S, by + .045, bx + bw).concat(1), atS(S, by - .045, bx + bw).concat(1)]), circ(...atS(S, by, bx), bw * .24)]);
        P.line(curve([V[0], atS(S, .86, -ch.neckW * 1.1 + off * .3), V[2]]), .9);
        P.line(curve([V[1], atS(S, .86, ch.neckW * 1.2 + off * .6), V[2]]), .9);
        P.line(curve([V[2], atS(S, .1, vx + belly * .5), tl ? atS(S, lo + .03 + tl.s, vx + hw * .3 + tl.w) : atS(S, lo + .03, vx + hw * .3)]), .9);
        for (const sb of [.40, .22]) P.shape(circ(...atS(S, sb, vx + 5 + (sb > .3 ? bust * .15 : belly * .4)), Math.max(3, b.sh * .1)), top.buttons || '#D8A84E', .45);
        P.line(seg(atS(S, lo + .24, off + hw * .1), atS(S, lo + .24, off + hw * .5)), .9);
        // squared up, his hanging sleeves cover the chest sides: the badge drops beside the lapel point to stay in view
        const tk = clamp((S.turn - .25) / .45, 0, 1);
        if (top.badge) drawBadge(P, S, T, .54 + .16 * tk, off + ((b.chest + e) * kF + bust - off) * (.28 + .22 * tk), 1 - .42 * S.turn, top.badge);
      } else {
        P.line(curve([atS(S, 1.0, 0), atS(S, .4, 0), tl ? atS(S, lo + tl.s, tl.w) : atS(S, lo, 0)]), .8);
        P.line(curve([atS(S, 1.0, -ch.neckW * .8), atS(S, .97, 0), atS(S, 1.0, ch.neckW * .8)]), .9);
      }
      if (top.radio) {
        // his right hip (the near side when he faces screen right), inside the hanging sleeve; in profile it slides to
        // the back of the hip, behind the arm; seen from behind it sits screen right
        const kB = 1 - .38 * S.turn, tu = S.turn, rw = bk ? hw * .34 : off - (off + hw * kB) * (.34 + .16 * tu + .45 * Math.pow(tu, 6));
        drawRadio(P, S, T, -.10, rw, bk ? 1 : -1, 1 - .35 * S.turn, top.radio);
      }
    } else if (top.type === 'puffer') {
      drawPuffer(P, g, ch, S);
    } else if (top.type === 'slip') {
      const hem = top.hem || -.9;
      const rows = [[hem, b.hip + 26, 1, 4, 6], [hem + .3, b.hip + 14, 0, 2, b.butt || 0], [-.02, b.hip + 4, 0, 0, b.butt || 0], [.42, b.waist + 2], [.66, b.chest + 2, 0, bust], [.76, b.chest + 1, 1, bust]];
      const dp = blob(torsoPts(S, rows, ch));
      P.shape(dp, top.color, 0);
      // straps
      P.line(seg(atS(S, .76, -b.chest * .55), atS(S, .97, -b.sh * .62)), 1.6, top.color);
      P.line(seg(atS(S, .76, b.chest * .55), atS(S, .97, b.sh * .58)), 1.6, top.color);
      // sheen + a side seam + hem line
      P.hl(curve([atS(S, .3, b.waist * .5), atS(S, .0, b.hip * .62), atS(S, -.3, b.hip * .7)]), 1.4);
      P.hl(curve([atS(S, .55, -b.chest * .55), atS(S, .5, -b.chest * .5)]), 1.4);
      P.line(curve([atS(S, hem + .32, (b.hip + 10) * .22), atS(S, hem + .06, (b.hip + 22) * .3)]), .9);
      P.line(curve([atS(S, .76, -b.chest * .9), atS(S, .79, 0), atS(S, .76, b.chest * .9)]), .9);
    }
    if (S.sh0) drawShoulderMass(P, ch, S);
  }
  // ---- v2 follow-through helpers: the hem's lag at spine height s0, in spine terms (w across, s along), and a torso
  //      row shifted by it, the trailing side flared
  function hemLag(S, s0, gain) {
    if (!S.fol || !S.fol.hem) return null;
    const l = mul(S.fol.hem, gain || 1), n = S.sn(s0), tn = norm(sub(S.spine(s0 + .02), S.spine(s0)));
    return { w: dot(l, n), s: dot(l, tn) / S.T };
  }
  function lagRow(r, hl, k) {
    const d = hl.w * k, fl = Math.abs(d) * .45;
    return [r[0] + hl.s * k, r[1], r[2], (r[3] || 0) + d + (d > 0 ? fl : 0), (r[4] || 0) - d + (d < 0 ? fl : 0)];
  }
  // ---- v2: a shoulder that leads (aX.lead / aX.up) drags the top's shoulder with it
  function drawShoulderMass(P, ch, S) {
    const top = ch.top || {}, col = top.type === 'vest' ? top.color : (top.color || ch.skin);
    P.set('torso');
    for (const k of ['B', 'F']) {
      const a = S.sh0[k], b2 = S['sh' + k];
      if (dist(a, b2) < 1) continue;
      const r = (ch.armW.up + (top.sleeveEase || 0) + 6) * .5;
      P.shape([capsule(a, b2, r * 1.05, r)], col, 0);
    }
  }
  // the guard's two security cues, in torso px around a spine point (s0 along the spine, w0 across it; kw squeezes
  // the width as the body turns). Badge: a brass shield with a stamped star. Radio: a black handset, a short
  // antenna on its outer edge (side -1 | 1), a speaker grille and a knob.
  function drawBadge(P, S, T, s0, w0, kw, col) {
    const pt = (dx, dy, c) => { const q = atS(S, s0 + dy / T, w0 + dx * kw); if (c) q.push(1); return q; };
    const W = 15, H = 18;
    P.shape(blob([pt(-W / 2, H * .38, 1), pt(0, H * .52, 1), pt(W / 2, H * .38, 1), pt(W * .47, -H * .06), pt(0, -H * .5, 1), pt(-W * .47, -H * .06)]), col, .5);
    const st = [];
    for (let i = 0; i < 10; i++) { const a = -Math.PI / 2 + i * Math.PI / 5, r = i % 2 ? 1.5 : 3.7; st.push(pt(Math.cos(a) * r, -Math.sin(a) * r + H * .02 - 1)); }
    P.shape(poly(st, true), '#9a6f2c', 0);
  }
  function drawRadio(P, S, T, s0, w0, side, kw, col) {
    const pt = (dx, dy, c) => { const q = atS(S, s0 + dy / T, w0 + dx * kw); if (c) q.push(1); return q; };
    const W = 13, H = 22, r = 3, ax = side * W * .26;
    P.shape([capsule(pt(ax, H / 2 - 2), pt(ax, H / 2 + 11), 1.9, 1.7), circ(...pt(ax, H / 2 + 11.5), 2.5)], col, .4);
    P.shape(poly([pt(-W / 2 + r, H / 2), pt(W / 2 - r, H / 2), pt(W / 2, H / 2 - r), pt(W / 2, -H / 2 + r), pt(W / 2 - r, -H / 2), pt(-W / 2 + r, -H / 2), pt(-W / 2, -H / 2 + r), pt(-W / 2, H / 2 - r)], true), col, .5);
    P.shape(poly([pt(-side * W * .3 - 1.6, H / 2), pt(-side * W * .3 + 1.6, H / 2), pt(-side * W * .3 + 1.6, H / 2 + 3), pt(-side * W * .3 - 1.6, H / 2 + 3)], true), col, .35);
    for (const y of [-H * .12, -H * .26, -H * .40]) P.line(seg(pt(-W * .28, y), pt(W * .28, y)), .7, '#6a6674');
  }
  function drawPrint(gg, S, ch, col) {
    const rnd = mulberry32(ch.seed * 101 + 7), T = S.T, b = ch.body;
    gg.strokeStyle = col; gg.lineWidth = 2.2; gg.lineCap = 'round'; gg.lineJoin = 'round';
    for (let i = 0; i < 16; i++) {
      const s = -.1 + rnd() * 1.1, w = (rnd() * 2 - 1) * (b.waist + 30);
      const c = atS(S, s, w), a = rnd() * TAU, k = 10 + rnd() * 6;
      // a little palm leaf: a spine with three pairs of strokes
      const d = [Math.cos(a), Math.sin(a)], n = perp(d);
      gg.beginPath(); gg.moveTo(c[0] - d[0] * k, c[1] - d[1] * k); gg.lineTo(c[0] + d[0] * k, c[1] + d[1] * k);
      for (let j = -1; j <= 1; j++) { const q = add(c, mul(d, j * k * .55)); gg.moveTo(q[0], q[1]); gg.lineTo(q[0] + (n[0] + d[0]) * k * .5, q[1] + (n[1] + d[1]) * k * .5); gg.moveTo(q[0], q[1]); gg.lineTo(q[0] + (-n[0] + d[0]) * k * .5, q[1] + (-n[1] + d[1]) * k * .5); }
      gg.stroke();
    }
  }
  function drawPuffer(P, g, ch, S) {
    const b = ch.body, top = ch.top, W0 = top.w || 100, lo = top.low || -.9, rows = top.rows || 5;
    const kF = 1 - .2 * S.turn, kB = 1 - .3 * S.turn, hiS = 1.0, N = rows * 2;
    const wAt = s => { const u = clamp((s - lo) / (hiS - lo), 0, 1); return W0 * (.8 + .2 * Math.sin(u * Math.PI * .95 + .15)); };
    // outline: pillows pinched at every seam
    const F = [], Bk = [];
    for (let i = 0; i <= N; i++) {
      const s = lo + (hiS - lo) * i / N, w = wAt(s) + (i % 2 ? 13 : -6);
      F.push(atS(S, s, w * kF)); Bk.push(atS(S, s, -w * kB));
    }
    const pts = F.concat([atS(S, hiS + .1, W0 * .5 * kF), atS(S, hiS + .13, 0), atS(S, hiS + .1, -W0 * .5 * kB)], Bk.reverse());
    pts[0][2] = 1; pts[pts.length - 1][2] = 1;
    P.shape(blob(pts), top.color, 0);
    // seams across, cell seams down, zip
    for (let i = 1; i < rows; i++) {
      const s = lo + (hiS - lo) * i / rows, w = wAt(s) - 6;
      P.line(curve([atS(S, s, -w * kB), atS(S, s - .045, -w * .4 * kB), atS(S, s - .05, 0), atS(S, s - .045, w * .4 * kF), atS(S, s, w * kF)]), 1);
    }
    for (let i = 0; i < rows; i++) {
      const sA = lo + (hiS - lo) * i / rows, sB = lo + (hiS - lo) * (i + 1) / rows;
      for (const j of [-1, 1]) { const x = j * W0 * (.5 + (i % 2) * .08) * (j < 0 ? kB : kF); P.line(curve([atS(S, sA + .05, x), atS(S, (sA + sB) / 2, x * 1.06), atS(S, sB - .06, x)]), .9); }
    }
    const zx = W0 * .45 * S.turn;
    P.line(curve([atS(S, hiS + .1, zx), atS(S, .4, zx + 4), atS(S, lo + .01, zx)]), 1);
  }
  function drawPufferCollar(P, g, ch, S) {
    const b = ch.body, top = ch.top, W0 = top.w || 100;
    P.set('collar');
    const c = S.spine(1.08), n = S.sn(1.08), up = norm(sub(S.spine(1.2), S.spine(1.0)));
    const w = W0 * .62, hgt = S.T * .2;
    const pts = [add(c, mul(n, -w)), add(add(c, mul(n, -w * .9)), mul(up, hgt * .8)), add(add(c, mul(n, -w * .2)), mul(up, hgt * 1.25)),
      add(add(c, mul(n, w * .5)), mul(up, hgt * 1.0)), add(add(c, mul(n, w * .95)), mul(up, hgt * .2)), add(add(c, mul(n, w * .6)), mul(up, -hgt * .35)), add(add(c, mul(n, -w * .5)), mul(up, -hgt * .35))];
    P.shape(blob(pts), top.color, 0);
    P.line(curve([add(c, mul(n, -w * .85)), add(add(c, mul(n, 0)), mul(up, hgt * .05)), add(c, mul(n, w * .85))]), 1);
    P.line(curve([add(add(c, mul(n, w * .3)), mul(up, hgt * .95)), add(add(c, mul(n, w * .36)), mul(up, hgt * .3))]), 1);
  }
  function drawToteWorn(P, g, ch, S) {
    const acc = ch.acc, b = ch.body;
    P.set('prop');
    const shp = S.shB, bagC = atS(S, -.05, -(b.hip + 30) * (1 - .38 * S.turn));
    const w = 64, hgt = 70;
    const bag = blob([[bagC[0] - w * .5, bagC[1] - hgt * .3, 1], [bagC[0] + w * .5, bagC[1] - hgt * .3, 1], [bagC[0] + w * .58, bagC[1] + hgt * .7, 1], [bagC[0] - w * .58, bagC[1] + hgt * .7, 1]]);
    P.line(curve([[bagC[0] - w * .3, bagC[1] - hgt * .3], lerp2(shp, [bagC[0] - w * .3, bagC[1]], .5), add(shp, [-4, -6])]), 2.2, acc.tote);
    P.shape(bag, acc.tote, 0);
    P.line(curve([[bagC[0] - w * .5, bagC[1] - hgt * .2], [bagC[0] + w * .5, bagC[1] - hgt * .2]]), .9);
    P.line(circ(bagC[0], bagC[1] + hgt * .22, 10), 1);
    P.line(curve([add(shp, [4, -6]), lerp2(shp, [bagC[0] + w * .3, bagC[1]], .5), [bagC[0] + w * .3, bagC[1] - hgt * .3]]), 2.2, acc.tote);
  }

  function drawNeckHead(P, g, ch, S, expr, o) {
    const top = ch.top || {};
    // hood behind the head
    if (top.type === 'hoodie' && headView(S, o) > .01) {
      P.set('hood');
      const h = ch.head;
      g.save(); g.translate(S.headBase[0], S.headBase[1]); g.rotate(S.lean);
      P.shape(blob(S_([[-.62, .30], [-.72, -.40], [-.52, -.98], [0, -1.14], [.52, -.98], [.72, -.40], [.62, .30], [0, .22]], h)), top.color, 0);
      P.line(curve(S_([[-.50, .10], [-.58, -.50], [-.30, -.94], [0, -1.0], [.30, -.94], [.58, -.50], [.50, .10]], h)), 1);
      g.restore();
    } else if (top.type === 'hoodie') {
      P.set('hood');
      const h = ch.head;
      g.save(); g.translate(S.headBase[0], S.headBase[1]); g.rotate(S.lean);
      const hood = blob(S_([[-.10, .40], [-.70, .28], [-.86, -.3], [-.62, -.86], [-.16, -.98], [.16, -.7], [.1, -.1], [.22, .38]], h));
      P.shape(hood, top.color, 0);
      P.line(curve(S_([[-.52, .2], [-.66, -.3], [-.50, -.74], [-.18, -.84]], h)), 1);
      g.restore();
    }
    drawHead(P, g, ch, S, expr, o);
  }

  // ------------------------------------------------------------------ arms, sleeves, hands, props
  // an arm whose wrist is on or above the tabletop belongs to the 'table' layer (redrawn over the table's slab)
  // Ep01 full production: the upper sleeve of an arm behind a front-facing Sam, on the front layer (shoulder to just past
  // the elbow), so his torso never reads armless. Same sleeve widths as drawArm0; the forearm and hand stay behind.
  function drawUpperSleeve(P, g, ch, S, k) {
    const A = S[k], q = A.q || {}, side = k[1], top = ch.top || {};
    const nd = noodle(A.sh, A.el, A.wr, q.rr == null ? .85 : q.rr, q.c == null ? (q.b || -1) * .03 : q.c);
    let ue = .5, best = 1e9;
    for (let i = 0; i <= 40; i++) { const u = .2 + i * .015, d = dist(nAt(nd, u).p, A.el); if (d < best) { best = d; ue = u; } }
    const e = top.sleeveEase != null ? top.sleeveEase : (top.ease || 14), L = Math.min(top.sleeve || .3, 1), long = L > .8, u1 = Math.min(L, ue + .04);
    const sw = long ? wkeys([[0, ch.armW.up + e * .8 + 6], [.5, ch.armW.el + e * .7], [1, ch.armW.wr + e * .6]])
      : wkeys([[0, ch.armW.up + e + 6], [L * .6, ch.armW.up + e], [L, ch.armW.up + e + 6]]);
    P.set('arm' + side, false, true);
    const sl = skin(nd, sw, 0, u1, 'round', 'round');
    P.shape(sl.path, top.type === 'vest' ? top.shirt : top.color, 0);
    P.line(edge(sl, sideToward(sl, S.root), .45, .95, 5), .8);   // the inner edge against the vest
  }
  let o_wps = .5 / .7254;   // Ep01 §11: World's plateUnderGlass s in figure units (opts.plateS / scale)
  let o_fork = true, o_M0 = null, o_hold = { F: null, B: null };   // opts.fork (false: the hand grips, the page draws the fork, e.g. POPW.fork at info.forkGrip)
  function drawArm(P, g, ch, S, k, smears, holding, back) {
    const e = S.env || {};
    P.armTop = e.tableH != null && S[k].wr[1] <= -e.tableH + ch.hand * .35;
    const r = drawArm0(P, g, ch, S, k, smears, holding, back);
    P.armTop = false; return r;
  }
  function drawArm0(P, g, ch, S, k, smears, holding, back) {
    const A = S[k], q = A.q || {}, side = k[1];
    if (q.st) ch = Object.assign({}, ch, { armW: scaleW(ch.armW, 1 / Math.sqrt(1 + q.st)) });   // v2: a stretched arm thins
    const top = ch.top || {};
    let shape = q.s || 'relax';
    const part = 'arm' + side;
    const sm = smears.find(z => z.limb === k);
    // v2 smear drawings with a type: 'multi' (multiples of the arm along its path), 'stretch' (one rubber arm
    // spanning where the hand was and where it is), 'brush' (a dry-brush trail). No type = the round-1 ribbon.
    if (sm && sm.type === 'multi') drawArmMultiples(P, g, ch, S, k, sm, holding, back);
    // stretch on a smear drawing
    let wr = A.wr, el = A.el;
    if (sm && sm.type === 'stretch') {
      const arc = smearArc(ch, S, k, sm);
      el = quad(arc.from, arc.via, arc.now, .45);
    } else if (sm) {
      const from = add(A.sh, mul(sm.from, S.A)), dir = sub(wr, from);
      wr = add(wr, mul(dir, .12)); el = add(el, mul(dir, .05));
    }
    const nd = noodle(A.sh, el, wr, sm && sm.type === 'stretch' ? 1 : (q.rr == null ? .85 : q.rr), q.c == null ? (q.b || -1) * .03 : q.c);
    const fl = S.fol && S.fol.arms ? S.fol.arms[side] : null;   // v2: the sleeve end trails the wrist for a drawing
    const end = nAt(nd, 1), ang = q.ra != null ? q.ra * D2R : Math.atan2(end.t[1], end.t[0]) + (q.r || 0) * D2R;   // Ep01: ra = an absolute hand angle (deg, local; 90 = down)
    const t = top.type, sleeveCol = t === 'vest' ? top.shirt : (top.armShade && !back ? top.armShade : top.color);   // Ep01 §7: armShade = a front sleeve's tone
    const fa = !back;
    const full = ['puffer', 'hoodie', 'jumper', 'cardigan', 'track'].includes(t);
    if (sm && sm.type === 'brush') { P.set(part, back, fa); if (!P.skip) drawBrushTrail(P, ch, S, k, sm, sm.col === 'sleeve' ? sleeveCol : sm.col || (full ? sleeveCol : ch.skin), ch.hand * .8); }   // Ep01: sm.col 'sleeve' | a colour
    else if (sm && sm.type !== 'multi' && sm.type !== 'stretch') { P.set(part, back, fa); if (!P.skip) drawLimbSmear(P, g, ch, S, k, sm, full ? sleeveCol : ch.skin, ch.hand * .7); }
    else if (sm && sm.type === 'stretch' && sm.lines !== false) { P.set(part, back, fa); if (!P.skip) smearLines(P, ch, S, k, sm); }
    // held things behind the hand (holding applies to the back hand)
    const isFree = holding && side === 'B' && shape !== 'phone';
    if (isFree && holding === 'tote') { P.set('prop', back, fa); drawToteHand(P, g, ch, wr); }
    if (isFree && holding === 'board') { P.set('prop', back, fa); drawBoard(P, g, add(wr, [ch.hand * .2, ch.leg * .3]), ch.leg * .9, (ch.acc || {}).board || PAL.lilac, '#fff', -78 * D2R, true); }
    if (isFree && (holding === 'fork' || holding === 'forkPotato')) shape = holding === 'fork' ? 'fork' : 'forkP';
    const fork = shape === 'fork' || shape === 'forkP';
    const H = ch.hand * (sm ? 1.06 : 1) * (q.hk || 1);   // v2 aX.hk: hand size (oversized in a longing reach)
    let tipInfo = wr;
    const drawTheHand = () => {
      if (shape === 'pocket') {
        P.set(part, back, fa);
        const e = nAt(nd, .9); const n = perp(e.t);
        P.line(curve([add(e.p, mul(n, ch.armW.wr * .9)), add(e.p, mul(e.t, 3)), add(e.p, mul(n, -ch.armW.wr * .9))]), 1);
        return;
      }
      P.set('hand' + side, back, fa);
      if (holding === 'cup' && side === 'B' && shape !== 'phone') drawCup(P, g, add(wr, mul(end.t, H * .45)), H);
      if (fork) {
        const tipL = add(wr, mul(A.fdir, FORK.tip * H));
        if (typeof o_fork === 'function') {
          // the page draws its own fork (e.g. POPW.fork) here, between the arm and the fist, in page coordinates
          P.flush(); const M = o_M0.inverse().multiply(g.getTransform());
          const pt = q => { const r = M.transformPoint(new DOMPoint(q[0], q[1])); return [r.x, r.y]; };
          const gp = pt(wr), tp2 = pt(tipL), dx = tp2[0] - gp[0], dy = tp2[1] - gp[1], L2 = Math.hypot(dx, dy);
          g.save(); g.setTransform(o_M0);
          o_fork(g, { grip: gp, tip: tp2, rot: Math.atan2(dx, -dy), len: L2, scale: L2 / 96, potato: shape === 'forkP' });
          g.restore();
        }
        P.extra.fork = o_fork === true ? drawFork(P, g, wr, A.fdir, H, shape === 'forkP') : tipL;
        P.extra.forkGrip = wr; P.extra.forkDir = A.fdir; P.extra.forkLen = FORK.tip * H;
      }
      const held = o_hold[side];
      if (held && held !== 'phone') { P.set('prop', back, fa); P.extra['prop' + side] = drawHeld(P, g, ch, held, wr, ang, H, q, side); P.set('hand' + side, back, fa); }
      const hs = held ? (q.hs || 'grip') : fork ? 'grip' : (holding && side === 'B' && ['tote', 'board', 'cup'].includes(holding) ? 'grip' : (holding === 'phone' && side === 'B' ? 'phone' : shape));
      drawHand(P, g, ch.gloves || ch.skin, H, wr, ang, hs, q.splay || q.fing ? { flip: q.flip != null ? q.flip : side === 'F', tt: q.tt, splay: q.splay, fl: q.fing, glint: q.glint } : { flip: q.flip != null ? q.flip : side === 'F', tt: q.tt, glint: q.glint });
      if (held === 'phone') { P.set('prop', back, fa); P.extra['prop' + side] = drawHeld(P, g, ch, held, wr, ang, H, q, side); P.set('hand' + side, back, fa); }   // Ep01: on top of the palm
      if (hs === 'phone' && q.glint) P.extra['prop' + side] = add(wr, rot([.42 * H, ((q.flip != null ? q.flip : side === 'F') ? .02 : -.02) * H], ang));   // Ep01: the screen centre
      if (hs === 'point') P.extra['tip' + side] = add(wr, rot([.98 * H, ((q.flip != null ? q.flip : side === 'F') ? .145 : -.145) * H], ang));   // v2: the index fingertip
      tipInfo = handInfoPt(q, wr, ang, end.t, H);   // Ep01 §11: aX.hi 'palm' = info at the drawn palm's centre; §18: 'aim' = at the aim point
    };
    P.set(part, back, fa);
    const awf = armWF(ch);
    const ends = shape === 'pocket' ? .9 : 1;
    const sk = skin(nd, awf, 0, ends, 'round', shape === 'pocket' ? 'flat' : 'round');
    if (t === 'puffer') {
      drawPufferSleeve(P, nd, ch, sleeveCol);
    } else if (t === 'hoodie') {
      P.shape(sk.path, ch.skin, 0);
      const sw = wkeys([[0, ch.armW.up + 30], [.5, ch.armW.el + 30], [.94, ch.armW.wr + 30], [1, ch.armW.wr + 24]]);
      const sl = skin(nd, sw, 0, .94, 'round', 'flat');
      P.shape(sl.path, sleeveCol, 0);
      P.line(across(sl, .86, 0), .9);
      if (nd.bend > .5) { const kn = nAt(nd, .5); P.line(curve([add(kn.p, rot(mul(kn.t, 8), .9)), add(kn.p, rot(mul(kn.t, -6), .9))]), .9); }
    } else if (t === 'jumper') {
      // sleeves run past the hands: an idle hand disappears inside, a busy one pokes its fingers out
      const show = !['relax', 'open', 'wave', 'palm'].includes(shape);
      if (show) drawTheHand();
      P.set(part, back, fa);
      const sw = wkeys([[0, ch.armW.up + 24], [.5, ch.armW.el + 22], [1, ch.armW.wr + 30]]);
      const ext = shape === 'pocket' ? 0 : show ? H * .1 : H * (top.long || .7);
      const sl = skin(nd, sw, 0, ends, 'round', shape === 'pocket' ? 'flat' : 'round', ext);
      P.shape(sl.path, sleeveCol, 0);
      if (shape !== 'pocket') P.line(across(sl, show ? .9 : .84, -2), .9);
      if (nd.bend > .5) { const kn = nAt(nd, .5); P.line(curve([add(kn.p, rot(mul(kn.t, 8), .9)), add(kn.p, rot(mul(kn.t, -6), .9))]), .9); }
      return show ? tipInfo : add(wr, mul(end.t, ext));
    } else {
      P.shape(sk.path, ch.skin, 0);
      if (ch.armW.bicep) P.line(curve([nAt(nd, .2).p, nAt(nd, .3).p].map((p2, i) => add(p2, mul(perp(nAt(nd, .25).t), ch.armW.up * .2 * (i ? 1 : .6))))), .8);
      if (['crop', 'tee', 'shirt', 'cardigan', 'track', 'boiler', 'vest', 'blazer'].includes(t)) {
        const e = top.sleeveEase != null ? top.sleeveEase : (top.ease || 14), L = Math.min(top.sleeve || .3, ends), long = L > .8;
        // a big shrug: the sleeve's shoulder cap slims so it tucks under the collar line instead of standing up
        const kc = S.p && S.p.shrug > .4 ? 1 - .45 * clamp((S.p.shrug - .4) / .6, 0, 1) : 1;
        const cap = w0 => kc < 1 ? Math.max(w0 * kc, ch.armW.up * 1.12 + 2) : w0;   // never narrower than the arm inside
        const sw = long ? wkeys([[0, cap(ch.armW.up + e * .8 + 6)], [.5, ch.armW.el + e * .7], [L - .1, ch.armW.wr + e * .6], [L, ch.armW.wr + e * .5]])
          : wkeys([[0, cap(ch.armW.up + e + 6)], [L * .6, ch.armW.up + e], [L, ch.armW.up + e + 6]]);
        const ndS = fl ? lagNoodle(nd, long ? mul(fl, .35) : fl, Math.max(.05, L - .35), L) : nd;
        const sl = skin(ndS, sw, 0, L, 'round', 'flat');
        P.shape(sl.path, sleeveCol, 0);
        if (top.roll) { const rb = skin(ndS, u => sw(u) + 9, L - .09, L + .01, 'flat', 'flat'); P.shape(rb.path, sleeveCol, 0); P.line(across(rb, 0, 0), .9); P.line(across(rb, 1, 0), .9); }
        else if (long && shape !== 'pocket') P.line(across(sl, (L - .07) / L, 0), .9);
        else if (!long) P.line(across(sl, .97, 0), .9);
        P.line(edge(sl, 'R', .55, long ? .7 : .9, 6), .8);
        if (top.stripe) { const e1 = long ? .86 : .95; P.line(edge(sl, 'L', .04, e1, 6), 1.6, top.stripe); P.line(edge(sl, 'L', .04, e1, 11), 1.6, top.stripe); }
        if (top.cuff && long) P.line(across(sl, (L - .14) / L, 0), 2, top.cuff);
        if (t === 'shirt' && top.print) P.deco(gg => { gg.save(); gg.clip(sl.path); drawPrint(gg, S, ch, top.print); gg.restore(); });
      }
      if (shape !== 'pocket' && !full) P.hl(edge(sk, 'L', .62, .72, ch.armW.fo * .2), 1.1);
    }
    drawTheHand();
    return tipInfo;
  }
  // a fork gripped in the fist, tines along dir (canvas-local); with a roast potato speared on it
  function drawFork(P, g, wr, dir, H, potato) {
    const n = perp(dir), a = add(wr, mul(dir, -FORK.back * H)), b = add(wr, mul(dir, FORK.len * H)), tip = add(wr, mul(dir, FORK.tip * H)), w = .05 * H;
    const neck = add(b, mul(dir, .1 * H));
    const head = blob([add(b, mul(n, -w * .8)), add(b, mul(n, w * .8)), add(neck, mul(n, w * 2.1)), [...add(tip, mul(n, w * 2.1)), 1], [...add(tip, mul(n, -w * 2.1)), 1], add(neck, mul(n, -w * 2.1))]);
    P.shape([capsule(a, b, w * 1.25, w * .7), head], '#ffffff', .55);
    for (const j of [-1, 1]) P.line(seg(add(add(b, mul(dir, .2 * H)), mul(n, j * w * .7)), add(tip, mul(n, j * w * .7))), .8);
    if (potato) {
      const c = add(wr, mul(dir, (FORK.tip - .02) * H));
      const P2 = (u, v) => add(c, add(mul(dir, u * H), mul(n, v * H)));
      P.shape([blob([P2(-.22, -.14), P2(-.02, -.23), P2(.2, -.16), P2(.25, .04), P2(.12, .21), P2(-.14, .19), P2(-.25, .04)])], PAL.potato, .6);
      P.line(curve([P2(-.08, -.1), P2(.06, .02)]), .8);
      P.hl(curve([P2(-.15, .07), P2(-.05, .13)]), 1.2);
    }
    return tip;
  }
  function drawPufferSleeve(P, nd, ch, col) {
    const segs = 4, paths = [], seps = [], w0 = ch.armW.up * 2.3;
    for (let i = 0; i < segs; i++) {
      const u0 = i / segs * .86, u1 = (i + 1) / segs * .86, a = nAt(nd, u0), b = nAt(nd, u1), m = nAt(nd, (u0 + u1) / 2);
      const L = dist(a.p, b.p) * .62 + 6, w = w0 * (1 - i * .08) / 2;
      paths.push(ell(m.p[0], m.p[1], L, w, Math.atan2(m.t[1], m.t[0])));
      if (i) seps.push(i);
    }
    const sk = skin(nd, armWF(ch), 0, 1, 'round', 'round');
    P.shape(sk.path, ch.skin, 0);
    P.shape(paths, col, col === '#ffffff' ? .55 : 0);
    for (const i of seps) { const u = i / segs * .86, s = nAt(nd, u), n = perp(s.t), w = w0 * (1 - i * .08) * .46;
      P.line(curve([add(s.p, mul(n, w)), add(s.p, mul(s.t, -4)), add(s.p, mul(n, -w))]), 1); }
    const e = nAt(nd, .86), n = perp(e.t);
    P.line(curve([add(e.p, mul(n, w0 * .3)), add(e.p, mul(e.t, 6)), add(e.p, mul(n, -w0 * .3))]), 1);
  }
  // ---- v2 smear helpers
  const scaleW = (o, k) => { const r = {}; for (const key in o) r[key] = typeof o[key] === 'number' ? o[key] * k : o[key]; return r; };
  function smearArc(ch, S, k, sm) {
    const isLeg = k[0] === 'l', now = isLeg ? S[k].ank : S[k].wr;
    const toW = q => isLeg ? [q[0] * S.L, q[1] * S.L - ch.ankle] : add(S[k].sh, mul(q, S.A));
    const from = toW(sm.from), root = isLeg ? S[k].hip : S[k].sh, m = lerp2(from, now, .5);
    return { from, now, root, via: sm.via ? toW(sm.via) : add(m, mul(sub(m, root), .3)) };
  }
  // multiples: n copies of the whole arm (sleeve, hand, prop) strung along the path, drawn under the real one
  function drawArmMultiples(P, g, ch, S, k, sm, holding, back) {
    const arc = smearArc(ch, S, k, sm), A = S[k], q = Object.assign({}, A.q || {}, { st: 0 }), n = sm.n || 2;
    const AL = S.A * (1 + ((A.q || {}).st || 0));
    for (let j = 1; j <= n; j++) {
      const t = j / (n + 1), wk = quad(arc.from, arc.via, arc.now, t);
      const el = ik(A.sh, wk, AL * .5, AL * .5, q.b == null ? -1 : q.b);
      const S2 = Object.assign({}, S, { [k]: Object.assign({}, A, { wr: wk, el, q }) });
      drawArm0(P, g, ch, S2, k, [], holding, back);
    }
  }
  // dry brush: broken parallel streaks in the limb's colour along the path, thick at the hand, plus two ink lines
  function drawBrushTrail(P, ch, S, k, sm, col, width) {
    const arc = smearArc(ch, S, k, sm), N = 18, pts = [];
    for (let i = 0; i <= N; i++) pts.push(quad(arc.from, arc.via, arc.now, i / N));
    const tan = i => norm(sub(pts[Math.min(N, i + 1)], pts[Math.max(0, i - 1)]));
    const rnd = mulberry32(ch.seed * 31 + (k === 'aF' ? 7 : 3)), m = sm.n || 6;
    for (let j = 0; j < m; j++) {
      const off = (j / (m - 1) - .5) * width, a = rnd() * .3, b = .9 + rnd() * .1, Lp = [], Rp = [];
      const w0 = width / m * (1.0 + rnd() * .5);
      for (let i = Math.round(N * a); i <= Math.round(N * b); i++) {
        const t = (i / N - a) / Math.max(.05, b - a), c = add(pts[i], mul(perp(tan(i)), off)), w = w0 * .5 * Math.pow(t, 1.3);
        Lp.push(add(c, mul(perp(tan(i)), w))); Rp.push(add(c, mul(perp(tan(i)), -w)));
      }
      if (Lp.length > 2) P.shape(blob(Lp.concat(Rp.reverse())), col, 0);
    }
    for (const j of [-1, 1]) {
      const q = [];
      for (let i = Math.round(N * .18); i <= Math.round(N * .7); i++) q.push(add(pts[i], mul(perp(tan(i)), j * width * .62)));
      if (q.length > 1) P.line(curve(q), .9);
    }
  }
  function smearLines(P, ch, S, k, sm) {
    const arc = smearArc(ch, S, k, sm), N = 14, pts = [];
    for (let i = 0; i <= N; i++) pts.push(quad(arc.from, arc.via, arc.now, i / N));
    const tan = i => norm(sub(pts[Math.min(N, i + 1)], pts[Math.max(0, i - 1)])), w = ch.hand * .5;
    for (let j = -1; j <= 1; j++) {
      const q = [];
      for (let i = Math.round(N * (.08 + Math.abs(j) * .1)); i <= Math.round(N * (.5 - Math.abs(j) * .06)); i++) q.push(add(pts[i], mul(perp(tan(i)), j * w)));
      if (q.length > 1) P.line(curve(q), .9);
    }
  }
  // a noodle whose end (from u0, fully by u1) is pushed by lag: cloth trailing the limb
  function lagNoodle(nd, lag, u0, u1) {
    // only the part of the lag across the limb: cloth swings out sideways, it does not slide along the bone
    const te = nd.tan[Math.min(nd.N - 1, Math.round(u1 * (nd.N - 1)))], ne = perp(te);
    lag = mul(ne, dot(lag, ne));
    const pts = nd.pts.map((p, i) => {
      const u = i / (nd.N - 1), t = u <= u0 ? 0 : u >= u1 ? 1 : (u - u0) / (u1 - u0), w = t * t * (3 - 2 * t);
      return add(p, mul(lag, w));
    });
    const tan = pts.map((p, i) => norm(sub(pts[Math.min(nd.N - 1, i + 1)], pts[Math.max(0, i - 1)])));
    return Object.assign({}, nd, { pts, tan });
  }
  function drawLimbSmear(P, g, ch, S, k, sm, col, width) {
    // a tapered ribbon in the limb's colour from where the hand/foot was to where it is, plus speed lines
    const isLeg = k[0] === 'l';
    const now = isLeg ? S[k].ank : S[k].wr;
    const toW = q => isLeg ? [q[0] * S.L, q[1] * S.L - ch.ankle] : add(S[k].sh, mul(q, S.A));
    const from = toW(sm.from), root = isLeg ? S[k].hip : S[k].sh;
    const m = lerp2(from, now, .5);
    const via = sm.via ? toW(sm.via) : add(m, mul(sub(m, root), .3));
    const N = 14, pts = [];
    for (let i = 0; i <= N; i++) pts.push(quad(from, via, now, i / N));
    const t0 = .3, Lp = [], Rp = [], tan = i => norm(sub(pts[Math.min(N, i + 1)], pts[Math.max(0, i - 1)]));
    for (let i = Math.round(N * t0); i <= N; i++) {
      const t = (i / N - t0) / (1 - t0), c = pts[i], n = perp(tan(i)), w = width * .5 * Math.pow(t, 1.6);
      Lp.push(add(c, mul(n, w))); Rp.push(add(c, mul(n, -w)));
    }
    P.shape(blob(Lp.concat(Rp.reverse())), col, 0);
    for (let j = -1; j <= 1; j++) {
      const q = [];
      for (let i = Math.round(N * (.12 + Math.abs(j) * .12)); i <= Math.round(N * (.62 - Math.abs(j) * .06)); i++) q.push(add(pts[i], mul(perp(tan(i)), j * width * .3)));
      if (q.length > 1) P.line(curve(q), .9);
    }
  }
  function drawToteHand(P, g, ch, wr) {
    const col = (ch.acc || {}).tote || PAL.tangerine, w = 66, h = 74;
    const c = add(wr, [0, ch.hand * .5 + h * .55]);
    P.line(curve([[c[0] - w * .28, c[1] - h * .5], [wr[0] - 6, wr[1] + 4], [wr[0], wr[1] + 2]]), 2.2, col);
    P.shape(blob([[c[0] - w * .5, c[1] - h * .5, 1], [c[0] + w * .5, c[1] - h * .5, 1], [c[0] + w * .58, c[1] + h * .5, 1], [c[0] - w * .58, c[1] + h * .5, 1]]), col, 0);
    P.line(circ(c[0], c[1] + h * .1, 10), 1);
    P.line(curve([[c[0] + w * .28, c[1] - h * .5], [wr[0] + 6, wr[1] + 4], [wr[0] + 2, wr[1] + 2]]), 2.2, col);
  }
  function drawCup(P, g, c, H) {
    const w = H * .42, h = H * .56;
    P.shape(blob([[c[0] - w * .5, c[1] - h * .5, 1], [c[0] + w * .5, c[1] - h * .5, 1], [c[0] + w * .4, c[1] + h * .5, 1], [c[0] - w * .4, c[1] + h * .5, 1]]), '#ffffff', 1);
    P.shape(blob([[c[0] - w * .56, c[1] - h * .5, 1], [c[0] + w * .56, c[1] - h * .5, 1], [c[0] + w * .52, c[1] - h * .36, 1], [c[0] - w * .52, c[1] - h * .36, 1]]), INK, 0);
  }
  function drawBoard(P, g, at, Lb, col, wheel, ang, vertical) {
    g.save(); g.translate(at[0], at[1]); if (ang) g.rotate(ang);
    const t = Lb * .05, wr = Lb * .055, y = vertical ? 0 : -(wr * 2 + Lb * .03);
    const deck = blob([[-Lb * .5, y - t * 2.4], [-Lb * .40, y - t * .6], [Lb * .40, y - t * .6], [Lb * .5, y - t * 2.4], [Lb * .52, y - t * 1.2], [Lb * .42, y + t * .5], [-Lb * .42, y + t * .5], [-Lb * .52, y - t * 1.2]]);
    P.shape([poly([[-Lb * .3, y + t * .4], [-Lb * .26, y + t * .4 + wr * .9], [-Lb * .22, y + t * .4]], true), poly([[Lb * .3, y + t * .4], [Lb * .26, y + t * .4 + wr * .9], [Lb * .22, y + t * .4]], true)], INK, 0);
    P.shape([circ(-Lb * .27, y + t * .5 + wr, wr), circ(Lb * .27, y + t * .5 + wr, wr)], wheel, 1);
    P.shape(deck, col, 0);
    P.line(curve([[-Lb * .38, y + t * .3], [0, y + t * .5], [Lb * .38, y + t * .3]]), .9);
    P.hl(curve([[-Lb * .25, y - t * .2], [-Lb * .1, y - t * .1]]), 1.3);
    g.restore();
  }

  // ------------------------------------------------------------------ dog
  // pose: { y: body lift (leg units, 0 = standing), tilt (deg, + = nose up), paws: [frontFar, frontNear, hindFar, hindNear] as [dx, dy] in leg units
  //         from their shoulder/hip, head: tilt, tail: angle (deg from horizontal back), mouth: 'open'|'smile', ear: flop amount }
  const DP = (y, tilt, paws, head, tail, x2) => Object.assign({ y, tilt, paws, head, tail }, x2);
  const DOGPOSES = {
    stand: { loop: true, hold: 6, keys: [DP(0, 0, [[.02, 1], [.08, 1], [-.04, 1], [.04, 1]], -8, 50, { mouth: 'open' }), DP(0, 0, [[.02, 1], [.08, 1], [-.04, 1], [.04, 1]], -4, 70, { mouth: 'open' })] },
    walk: { loop: true, hold: 1, stride: .3, keys: [0, 1, 2, 3, 4, 5, 6, 7].map(i => { const a = i / 8 * TAU; const sw = (ph) => [Math.sin(a + ph) * .32, 1 - Math.max(0, Math.cos(a + ph)) * .22];
      return DP(Math.abs(Math.sin(a * 2)) * .03, 0, [sw(Math.PI), sw(0), sw(0 + .5), sw(Math.PI + .5)], -6 + Math.sin(a * 2) * 3, 40 + Math.sin(a * 2) * 30, { mouth: 'open' }); }) },
    run: { loop: true, hold: 1, stride: .55, keys: [
      DP(.10, -6, [[.55, .78], [.40, .86], [-.50, .80], [-.36, .88]], -14, 10, { mouth: 'open', ear: 1.4 }),
      DP(.18, 0, [[.2, .62], [.06, .66], [-.1, .62], [-.2, .64]], -10, 20, { mouth: 'open', ear: 1.6, sq: [.9, 1.05] }),
      DP(.06, 6, [[-.40, .86], [-.28, .92], [.42, .80], [.30, .86]], -4, 30, { mouth: 'open', ear: 1, sq: [1.08, .95] }),
      DP(.14, 0, [[.1, .7], [-.04, .74], [.12, .72], [.02, .7]], -8, 16, { mouth: 'open', ear: 1.3 })] },
    sit: { loop: true, hold: 8, keys: [DP(-.2, 30, [[.04, 1.2], [.12, 1.2], [.5, .30], [.58, .34]], 24, 120, { mouth: 'open', sit: 1 }), DP(-.2, 30, [[.04, 1.2], [.12, 1.2], [.5, .30], [.58, .34]], 30, 150, { mouth: 'open', sit: 1 })] },
    jump: { loop: true, hold: 2, keys: [DP(.55, 24, [[.36, .5], [.48, .44], [-.55, .9], [-.45, .95]], 14, -20, { mouth: 'open', ear: 2 }), DP(.62, 20, [[.42, .4], [.55, .36], [-.5, .84], [-.4, .9]], 12, -10, { mouth: 'open', ear: 2.2 })] },
    // sitting up (fits under a dining table at ~.6 scale), mouth wide, SNAP with a potato, happy chew. info.mouth = the target
    catch: { loop: false, hold: 2, hero: 1, keys: [
      DP(-.2, 58, [[.36, .55], [.46, .5], [.5, .3], [.6, .34]], 40, 130, { mouth: 'smile', sit: 1, fr: 4 }),
      DP(-.18, 62, [[.40, .48], [.52, .42], [.5, .3], [.6, .34]], 66, 150, { mouth: 'wide', sit: 1, ear: 1.3, fr: 2 }),
      DP(-.22, 54, [[.36, .55], [.46, .5], [.5, .3], [.6, .34]], 44, 170, { mouth: 'shut', potato: 1, sit: 1, eye: 'squint', sq: [1.08, .93], fr: 2 }),
      DP(-.2, 58, [[.36, .55], [.46, .5], [.5, .3], [.6, .34]], 38, 120, { mouth: 'smile', chew: 1, sit: 1, eye: 'arc', fr: 8 })] },
    beg: { loop: true, hold: 6, keys: [DP(-.2, 58, [[.36, .55], [.46, .5], [.5, .3], [.6, .34]], 40, 130, { mouth: 'open', sit: 1 }), DP(-.2, 58, [[.38, .45], [.5, .4], [.5, .3], [.6, .34]], 46, 150, { mouth: 'open', sit: 1 })] }
  };
  function dogFigure(g, ch, o) {
    const def = DOGPOSES[o.pose] || DOGPOSES.stand, pk = pickKey(def, o), p = pk.key;
    const scale = o.scale == null ? 1 : o.scale, facing = (o.facing || 1) < 0 ? -1 : 1;
    g.save(); g.translate(o.x || 0, o.y || 0); g.scale(scale * facing, scale);
    if (p.sq) g.scale(p.sq[0], p.sq[1]);
    const lw = (o.lw || 2.6 * Math.pow(scale, .6)) / scale;
    const P = new Painter(g, lw, parseAbsent(o.absent), o.absentColor, o.layer, o.absentFill);
    const Ld = ch.leg, Bl = ch.body, Bh = ch.bodyH, tl = (p.tilt || 0) * D2R, h = ch.head, sn = ch.snout;
    let dogMouth = null;
    const mid = [0, -(Ld + Bh * .2) - (p.y || 0) * Ld];
    const ax = [Math.cos(-tl), Math.sin(-tl)], ay = perp(ax);        // ax: tail→chest, ay: points down (belly)
    const at = (c, a, b2) => add(add(c, mul(ax, a)), mul(ay, b2));
    const sh = at(mid, Bl * .36, 0), hp = at(mid, -Bl * .36, 0);
    const legAt = (root, pw, b) => { const f = add(root, [pw[0] * Ld, pw[1] * Ld]); return { root, f, k: ik(root, f, Ld * .5, Ld * .5, b) }; };
    const legs = [legAt(at(sh, -10, 0), p.paws[0], -1), legAt(at(sh, 6, 4), p.paws[1], -1), legAt(at(hp, -6, 0), p.paws[2], 1), legAt(at(hp, 8, 4), p.paws[3], 1)];
    const lwf = wkeys([[0, ch.legW * 1.7], [.35, ch.legW * 1.05], [.6, ch.legW * .95], [1, ch.legW * .8]]);
    const dark = shade(ch.color, -.14);
    const paw = (lgx, near, part) => {
      P.set(part);
      const nd = noodle(lgx.root, lgx.k, lgx.f, .8, 0), sk = skin(nd, lwf, 0, 1, 'round', 'round');
      P.shape(sk.path, near ? ch.color : dark, 0);
      const pp = blob([[lgx.f[0] - ch.paw * .45, lgx.f[1] - ch.paw * .3], [lgx.f[0] + ch.paw * .5, lgx.f[1] - ch.paw * .28], [lgx.f[0] + ch.paw * .9, lgx.f[1] + ch.paw * .25], [lgx.f[0] + ch.paw * .7, lgx.f[1] + ch.paw * .4, 1], [lgx.f[0] - ch.paw * .45, lgx.f[1] + ch.paw * .4, 1]]);
      P.shape(pp, near ? ch.patch : shade(ch.patch, -.1), 0);
      P.line(seg([lgx.f[0] + ch.paw * .45, lgx.f[1] + ch.paw * .05], [lgx.f[0] + ch.paw * .42, lgx.f[1] + ch.paw * .38]), .85);
      P.line(seg([lgx.f[0] + ch.paw * .15, lgx.f[1] + ch.paw * .02], [lgx.f[0] + ch.paw * .12, lgx.f[1] + ch.paw * .38]), .85);
      if (near) P.hl(edge(sk, 'R', .45, .6, ch.legW * .2), 1.1);
    };
    paw(legs[0], false, 'legF'); paw(legs[2], false, 'legF');
    // tail: a noodle that curls up and wags on the t clock
    P.set('torso');
    const wag = o.t != null ? (Math.floor(o.t * 12) % 2 ? 14 : -10) : 0;
    const ta = ((p.tail == null ? 40 : p.tail) + wag) * D2R;
    const tb = at(hp, -Bh * .36, -Bh * .18), tdir = rot(mul(ax, -1), ta);
    const tk = add(tb, mul(tdir, Ld * .42)), te = add(tk, rot(mul(tdir, Ld * .38), .7));
    P.shape(skin(noodle(tb, tk, te, 1, .06), wkeys([[0, 20], [.7, 12], [1, 8]]), 0, 1, 'round', 'round').path, ch.color, 0);
    // body: a deep chest, tucked waist, round rump
    const body = blob([at(hp, -Bh * .5, -Bh * .12), at(hp, -Bh * .2, -Bh * .5), at(mid, 0, -Bh * .44), at(sh, -Bh * .1, -Bh * .56), at(sh, Bh * .4, -Bh * .3), at(sh, Bh * .44, Bh * .14),
      at(sh, Bh * .1, Bh * .56), at(mid, -Bl * .05, Bh * .22), at(hp, Bh * .1, Bh * .4), at(hp, -Bh * .36, Bh * .32)]);
    P.shape(body, ch.color, 0);
    P.deco(gg => { gg.save(); gg.clip(body); gg.fillStyle = ch.patch; gg.fill(ell(...at(sh, Bh * .36, Bh * .4), Bh * .42, Bh * .5, -tl)); gg.restore(); });
    if (p.sit) P.line(curve([at(hp, -Bh * .1, -Bh * .1), at(hp, Bh * .26, Bh * .16), at(hp, Bh * .1, Bh * .4)]), .9);
    P.line(curve([at(mid, -Bl * .1, Bh * .26), at(mid, Bl * .05, Bh * .2)]), .8);
    P.hl(curve([at(mid, -Bl * .2, -Bh * .3), at(mid, Bl * .05, -Bh * .34)]), 1.3);
    paw(legs[1], true, 'legB'); paw(legs[3], true, 'legB');
    // neck + head
    P.set('head');
    const hb = at(sh, Bh * .5, -Bh * .62);
    const ha = -tl + (p.head || 0) * D2R;
    P.shape(capsule(at(sh, Bh * .12, -Bh * .12), hb, Bh * .36, h * .3), ch.color, 0);
    g.save(); g.translate(hb[0], hb[1]); g.rotate(ha);
    const Hh = pts => S_(pts, h);
    const head = blob(Hh([[-.42, -.46], [-.32, -.84], [.04, -.96], [.34, -.82], [.46, -.66], [.7 + sn / h * .3, -.64], [.38 + sn / h, -.6], [.46 + sn / h, -.44], [.40 + sn / h, -.28], [.26 + sn / h * .6, -.22], [.3, -.14], [-.06, -.06], [-.36, -.18]]));
    P.shape(head, ch.color, 0);
    P.deco(gg => { gg.save(); gg.clip(head); gg.fillStyle = ch.patch; gg.fill(ell(h * .42 + sn * .55, -h * .3, sn * .62, h * .17, 0)); gg.restore(); });
    P.set('face');
    P.shape(blob(Hh([[.34 + sn / h, -.68], [.5 + sn / h, -.66], [.52 + sn / h, -.52], [.40 + sn / h, -.5]])), ch.nose, 0);
    if (p.eye === 'arc') P.line(arcP(h * .26, -h * .61, h * .07, Math.PI * 1.1, Math.PI * 1.9), 1.1);
    else if (p.eye === 'squint') P.line(curve(Hh([[.19, -.69], [.31, -.64], [.20, -.59]])), 1.1);
    else P.dot(h * .26, -h * .64, h * .058);
    P.line(curve(Hh([[.16, -.76], [.28, -.80], [.38, -.74]])), 1.1);
    const mo = g.getTransform().transformPoint(new DOMPoint(h * (.36 + sn / h * .75), -h * .26));
    dogMouth = [mo.x, mo.y];
    if (p.mouth === 'wide') {
      P.shape(blob(Hh([[.28, -.30], [.40 + sn / h * .95, -.37], [.36 + sn / h * .8, .14], [.24, -.02]])), '#5b1020', 1);
      P.shape(capsule(Hh([[.30 + sn / h * .3, .0]])[0], Hh([[.30 + sn / h * .6, .06]])[0], h * .1, h * .1), PAL.pink, 0);
    } else if (p.mouth === 'shut' || p.mouth === 'smile') {
      P.line(curve(Hh([[.28, -.25], [.40 + sn / h * .5, p.mouth === 'smile' ? -.21 : -.26], [.40 + sn / h * .95, -.32]])), 1.1);
      if (p.potato) { const c = Hh([[.42 + sn / h * .9, -.27]])[0]; P.shape([blob([[c[0] - h * .16, c[1] - h * .04], [c[0] - h * .02, c[1] - h * .16], [c[0] + h * .15, c[1] - h * .08], [c[0] + h * .14, c[1] + h * .1], [c[0] - h * .08, c[1] + h * .14]])], PAL.potato, .6); }
      if (p.chew || p.potato) P.line(arcP(h * .22, -h * .30, h * .1, -1.1, 1.1), .9);
    } else if (p.mouth === 'open') {
      const m = blob(Hh([[.30, -.26], [.40 + sn / h * .95, -.32], [.30 + sn / h * .7, -.12], [.28, -.16]]));
      P.shape(m, '#5b1020', 1);
      P.shape(capsule(Hh([[.30 + sn / h * .5, -.16]])[0], Hh([[.34 + sn / h * .5, .08]])[0], h * .1, h * .11), PAL.pink, 1);
      P.line(seg(Hh([[.32 + sn / h * .5, -.08]])[0], Hh([[.33 + sn / h * .5, .04]])[0]), .8);
    } else P.line(curve(Hh([[.30, -.24], [.40 + sn / h * .95, -.32]])), 1);
    // floppy ear: flies up when moving fast
    P.set('hair');
    const ef = (p.ear || 1) - 1;
    P.ink(blob(Hh([[-.10, -.92], [.12, -.84], [.04 - ef * .2, -.5 - ef * .4], [-.14 - ef * .5, -.14 - ef * .7], [-.36 - ef * .4, -.12 - ef * .5], [-.38, -.52], [-.28, -.84]])), ch.ear);
    g.restore();
    // collar with a tag
    P.set('prop');
    const c0 = at(sh, Bh * .22, -Bh * .36), c1 = at(sh, Bh * .5, -Bh * .14);
    P.shape(capsule(c0, c1, 8, 8), ch.collar, 0);
    P.shape(circ(...add(lerp2(c0, c1, .6), [0, 12]), 7), PAL.yellow, 1);
    P.end();
    const M = g.getTransform(), tp = q => { const r = M.transformPoint(new DOMPoint(q[0], q[1])); return [r.x, r.y]; };
    const out = { mouth: dogMouth, head: tp(add(hb, [0, -h])), face: tp(add(hb, [h * .5, -h * .5])), hip: tp(hp), chest: tp(sh), footB: tp(legs[3].f), footF: tp(legs[1].f), handB: tp(legs[0].f), handF: tp(legs[1].f), drawing: pk.i, drawings: pk.n };
    out.top = out.head[1];
    g.restore();
    return out;
  }
  function shade(hex, k) {
    const n = parseInt(hex.slice(1), 16); let r = n >> 16, gg = n >> 8 & 255, b = n & 255;
    const f = c => clamp(Math.round(k < 0 ? c * (1 + k) : c + (255 - c) * k), 0, 255);
    return '#' + [f(r), f(gg), f(b)].map(x => x.toString(16).padStart(2, '0')).join('');
  }

  // ------------------------------------------------------------------ public helpers
  function hand(g, x, y, shape, o) {
    o = o || {}; const H = o.size || 60, sc = 1;
    g.save(); g.translate(x, y); if ((o.facing || 1) < 0) g.scale(-1, 1);
    const P = new Painter(g, o.lw || 2.6, parseAbsent(o.absent), o.absentColor);
    P.set('hand');
    const ang = (o.angle || 0) * D2R, fk = shape === 'fork' || shape === 'forkP';
    let out = { grip: [x, y] };
    if (fk) {   // a fist on a fork; o.forkAngle (deg, default: along the hand) points the tines
      const fa = (o.forkAngle == null ? (o.angle || 0) : o.forkAngle) * D2R, dir = [Math.cos(fa), Math.sin(fa)];
      const tip = o.fork === false ? mul(dir, FORK.tip * H) : drawFork(P, g, [0, 0], dir, H, shape === 'forkP');
      const sx = (o.facing || 1) < 0 ? -1 : 1, T = [x + tip[0] * sx, y + tip[1]];
      out = { grip: [x, y], tip: T, rot: Math.atan2(T[0] - x, -(T[1] - y)), len: FORK.tip * H, scale: FORK.tip * H / 96 };
    }
    drawHand(P, g, o.skin || CAST.dex.skin, H, [0, 0], ang, fk ? 'grip' : shape, { tt: o.tt || 0, flip: o.flip });
    P.end(); g.restore();
    return out;
  }
  function board(g, x, y, o) {
    o = o || {}; g.save(); g.translate(x, y);
    const P = new Painter(g, o.lw || 2.6, null, null); P.set('prop');
    drawBoard(P, g, [0, 0], o.length || 330, o.color || PAL.yellow, o.wheels || '#fff', (o.angle || 0) * D2R);
    g.restore();
  }
  function stride(who, pose, scale) {
    const ch = typeof who === 'string' ? CAST[who] : who, def = (ch.dog ? DOGPOSES : POSES)[pose];
    return def && def.stride ? def.stride * (ch.dog ? ch.leg : ch.leg) * (scale == null ? 1 : scale) : 0;
  }
  // ------------------------------------------------------------------ Ep01 §3-4: a diner seen from directly above
  // POPP.topdown(g, who, o) draws a seated diner from straight overhead at a POPW.dinnerTop seat: o.seat = the anchor
  // {x, y, s, rot} (friendSeat: rot π, the far side; youSeat: rot 0), or o.x / o.y / o.s / o.rot. Local frame (s 1,
  // rot 0): the chair centre at the origin, the diner faces up the page (-y), +x = the diner's right. dinnerTop's
  // places in it: table edge y -40, own plate (0, -113), fork (-100, -113), knife (100, -113), the right-hand glass
  // (134, -191) (the friend's = glassL), the bottle (-196, -183) (on her left). Head, shoulders, both arms and hands;
  // the chair is World's. Poses: POPP.tdPoses (below); o.pose, o.drawing or o.t (POPP.exposure / drawingAt take them).
  // o.fork: true (the kit draws the fork in her left fist) | false (not drawn; info only) | fn(g, {grip, tip, rot, len,
  // scale}) page px, like opts.fork. o.glass: fn(g, {x, y, s, lift}) draws the glass she lifts in td_clink (World's
  // glassTop at x, y, scale s) under her fingers; without it the kit draws none (info.glass says where it is).
  // info: hands {L, R} (hand centres), wristL / wristR, fork (tip), forkGrip, glass {x, y, s, lift} (td_clink),
  // head (crown centre), face (td_look_up), all page px; drawing, drawings.
  const TDP = {};
  const TDK = (x2) => X({ sh: [0, 0], twist: 0, breath: 0, head: { x: 0, y: -24, turn: 0, up: 0 }, expr: 'neutral',
    L: { h: [-70, -72], lift: 0, s: 'grip', r: 0, fork: 1, fd: 28 }, R: { h: [76, -70], lift: 0, s: 'relax', r: -8 } }, x2 || {});
  TDP.td_idle = { loop: true, keys: [TDK({ fr: 6 }), TDK({ breath: 1, sh: [0, -1], head: { y: -25 }, fr: 6 })] };                 // a breath, 1 s
  TDP.td_fork_tap = { loop: true, keys: [                                                                                      // tap, tap (loop)
    TDK({ L: { h: [-62, -78], fd: 24 }, fr: 2 }),
    TDK({ L: { h: [-60, -84], lift: .22, fd: 20 }, head: { y: -25 }, fr: 2 }),
    TDK({ L: { h: [-61, -80], lift: .05, fd: 23 }, fr: 2 })] };
  TDP.td_glance = { loop: false, hero: 3, keys: [                                                                              // to the bottle (her left) and back
    TDK({ fr: 3 }), TDK({ head: { turn: -18, x: -2 }, fr: 2 }), TDK({ head: { turn: -46, x: -5 }, twist: -4, fr: 2 }),
    TDK({ head: { turn: -52, x: -6 }, twist: -5, fr: 8 }), TDK({ head: { turn: -22, x: -2 }, twist: -2, fr: 2 }), TDK({ fr: 4 })] };
  TDP.td_look_up = { loop: false, hero: 2, keys: [                                                                             // the face tips up to camera, deadpan
    TDK({ fr: 3 }), TDK({ head: { up: .5, y: -22 }, sh: [0, 2], fr: 2 }), TDK({ head: { up: 1, y: -18 }, sh: [0, 3], expr: 'deadpan', fr: 12 }),
    TDK({ head: { up: 1, y: -18 }, sh: [0, 3], expr: 'calm', fr: 1 }), TDK({ head: { up: 1, y: -18 }, sh: [0, 3], expr: 'deadpan', fr: 12 })] };
  TDP.td_wave = { loop: true, keys: [                                                                                          // a small wave, right hand
    TDK({ R: { h: [64, -34], lift: .9, s: 'open', r: -16, splay: 1.2, palm: 1 }, head: { y: -23, x: -2 }, fr: 2 }),
    TDK({ R: { h: [68, -36], lift: .92, s: 'open', r: 12, splay: 1.2, palm: 1 }, head: { y: -23, x: -2 }, fr: 2 })] };
  TDP.td_pea_push = { loop: false, hero: 2, keys: [                                                                            // the fork nudges a pea across the plate
    TDK({ L: { h: [-66, -76], fd: 30 }, head: { y: -27, x: -2 }, fr: 2 }),
    TDK({ L: { h: [-58, -80], fd: 36 }, head: { y: -28, x: -3, turn: -4 }, fr: 2 }),
    TDK({ L: { h: [-48, -82], fd: 44 }, head: { y: -28, x: -2, turn: -2 }, fr: 2 }),
    TDK({ L: { h: [-38, -82], fd: 52 }, head: { y: -27, x: -1 }, fr: 4 })] };
  // td_clink: her right hand takes the glass (134, -191), lifts it toward the middle of the table, clinks (1s pair), holds
  TDP.td_clink = { loop: false, hero: 2, keys: [
    TDK({ sh: [4, -22], R: { h: [118, -168], s: 'grip', r: -30, glass: [134, -191, 0] }, head: { y: -30, x: 3, turn: 8 }, fr: 2 }),
    TDK({ sh: [3, -26], R: { h: [74, -186], lift: .45, s: 'grip', r: -40, glass: [92, -208, .45] }, head: { y: -30, x: 2, turn: 4 }, fr: 2 }),
    TDK({ sh: [2, -34], R: { h: [26, -182], lift: .55, s: 'grip', r: -48, glass: [42, -205, .55] }, head: { y: -33, x: 1 }, ones: 1 }),
    TDK({ sh: [2, -32], R: { h: [32, -176], lift: .58, s: 'grip', r: -46, glass: [48, -199, .58] }, head: { y: -32, x: 1 }, ones: 1 }),
    TDK({ sh: [2, -30], R: { h: [36, -173], lift: .55, s: 'grip', r: -44, glass: [52, -196, .55] }, head: { y: -31, x: 1 }, fr: 6 })] };
  const TD_NAMES = Object.keys(TDP);
  let TD_FACE = null;   // the friend's front head, measured once: where figure() puts the face at x = y = 0, scale 1
  function topdown(g, who, o) {
    o = o || {};
    const ch = typeof who === 'string' ? CAST[who] : who; if (!ch) throw new Error('POPP.topdown: unknown character ' + who);
    const def = TDP[o.pose] || TDP.td_idle, pk = pickKey(def, o), p = pk.key, td = ch.td || {};
    const st = o.seat || {}, s = (o.s != null ? o.s : st.s != null ? st.s : 1) * (o.scale || 1), rot = o.rot != null ? o.rot : (st.rot || 0);
    const ox = o.x != null ? o.x : (st.x || 0), oy = o.y != null ? o.y : (st.y || 0);
    const M0 = g.getTransform();
    g.save(); g.translate(ox, oy); g.rotate(rot); g.scale(s, s);
    const lw = (o.lw || 2.6 * Math.pow(s, .6)) / s, P = new Painter(g, lw, null, null, null, null);
    const top = td.top || (ch.top || {}).color || '#8c9e92', topSh = td.topShade || shade(top, -.12), hair = (ch.hair || {}).color || INK, skinC = ch.skin;
    const shc = [p.sh[0], 20 + p.sh[1]], tw = (p.twist || 0) * D2R, bk = 1 + .015 * (p.breath || 0);
    const atC = v => add(shc, rot2(v, tw));
    const H0 = 50, info = { hands: {}, drawing: pk.i, drawings: pk.n };
    const tp = q => { const M = g.getTransform(), r = M0.inverse().multiply(M).transformPoint(new DOMPoint(q[0], q[1])); return [r.x, r.y]; };
    const arm = (side) => {
      const q = p[side] || {}, sg = side === 'L' ? -1 : 1, lift = q.lift || 0, k = 1 + .25 * lift;
      const sh = atC([sg * 60 * bk, 0]), wr = q.h.slice();
      const d = sub(wr, sh), dl = Math.max(1, len(d)), n = [-d[1] / dl, d[0] / dl], out = n[0] * sg > 0 ? n : mul(n, -1);
      const el = add(lerp2(sh, wr, .4 - .06 * lift), mul(out, 14 + 6 * lift));
      const nd = noodle(sh, el, wr, .6, 0);
      const ue = .4, sl = ue + (1 - ue) * (td.sleeve || .55);
      P.set('arm' + side, false, true);
      P.shape(skin(nd, wkeys([[0, 30 * k], [ue, 27 * k], [.8, 23 * k], [1, 20 * k]]), 0, 1, 'round', 'round').path, skinC, 0);
      const slv = skin(nd, wkeys([[0, 38 * k], [ue, 33 * k], [sl - .02, 32 * k], [sl, 33 * k]]), 0, sl, 'round', 'flat');
      P.shape(slv.path, top, 0);
      P.line(across(slv, .985, 0), .9); P.line(across(slv, .93, 1), .7, topSh);   // the pushed-up cuff
      P.line(edge(slv, sideToward(slv, [0, 40]), .1, .45, 5), .8, topSh);
      const end = nAt(nd, 1), fa = Math.atan2(end.t[1], end.t[0]), H = H0 * k;
      let ang = fa + (q.r || 0) * D2R;
      if (q.fork) {
        const fd = [Math.sin((q.fd || 0) * D2R), -Math.cos((q.fd || 0) * D2R)]; ang = Math.atan2(fd[1], fd[0]);
        const grip = add(wr, mul(fd, .3 * H)), tip = add(grip, mul(fd, FORK.tip * H));
        if (typeof o.fork === 'function') { P.flush(); const gp = tp(grip), tq = tp(tip), dx = tq[0] - gp[0], dy = tq[1] - gp[1], L2 = Math.hypot(dx, dy);
          g.save(); g.setTransform(M0); o.fork(g, { grip: gp, tip: tq, rot: Math.atan2(dx, -dy), len: L2, scale: L2 / 96 }); g.restore(); }
        else if (o.fork !== false) { P.set('prop'); drawFork(P, g, grip, fd, H, false); }
        info.fork = tp(tip); info.forkGrip = tp(grip);
      }
      if (q.glass) {
        const gq = { x: q.glass[0], y: q.glass[1], lift: q.glass[2] || 0 }, gs = 1 + .25 * gq.lift;
        const pg = tp([gq.x, gq.y]); info.glass = { x: pg[0], y: pg[1], s: gs * s, lift: gq.lift };
        if (typeof o.glass === 'function') { P.flush(); g.save(); g.setTransform(M0); o.glass(g, info.glass); g.restore(); }
      }
      P.set('hand' + side, false, true);
      tdHand(P, skinC, wr, ang, H, q.s || 'relax', q.palm ? sg : -sg, q);
      info.hands[side] = tp(add(wr, rot2([.42 * H, 0], ang))); info['wrist' + side] = tp(wr);
    };
    const low = ['L', 'R'].filter(sd => (p[sd].lift || 0) < .35), high = ['L', 'R'].filter(sd => (p[sd].lift || 0) >= .35);
    for (const sd of low) arm(sd);
    // shoulders and back (a jumper from above), the collar ring behind the head, shoulder seams
    P.set('body');
    const tor = [[-74, -2], [-68, -17], [-34, -26], [0, -28], [34, -26], [68, -17], [74, -2], [71, 18], [52, 31], [0, 37], [-52, 31], [-71, 18]].map(v => atC([v[0] * bk, v[1]]));
    P.shape(blob(tor), top, 0);
    P.shape(ell(...atC([p.head.x * .4, -4]), 23, 16, tw), td.collar || '#e9dfca', 0);
    P.line(curve([atC([-23, -2]), atC([0, 12]), atC([23, -2])]), .9, topSh);
    for (const sg of [-1, 1]) P.line(curve([atC([sg * 30, 8]), atC([sg * 50, 6]), atC([sg * 64, -4])]), .8, topSh);
    P.line(curve([atC([-48, 30]), atC([0, 35]), atC([48, 30])]), .8, topSh);
    for (const sd of high) arm(sd);
    // head
    const hd = p.head || {}, hc = atC([hd.x || 0, hd.y == null ? -24 : hd.y]), up = o.up != null ? o.up : hd.up || 0, ht = tw + (hd.turn || 0) * D2R;
    P.set('head');
    g.save(); g.translate(hc[0], hc[1]); g.rotate(ht);
    if (up < .25) {
      // the crown: forehead and nose tip just showing in front (-y), the ears, the hair and her top bun
      P.shape([ell(0, -9, 25, 31, 0), ell(0, -35, 5.5, 5, 0)], skinC, 0);
      P.shape([ell(-26, 3, 6, 9, 0), ell(26, 3, 6, 9, 0)], skinC, 0);
      P.shape([ell(0, 3, 27, 30, 0)], hair, 0);
      for (const sx of [-1, -.4, .4, 1]) P.line(curve([[sx * 17, -21], [sx * 13, -6], [sx * 6, 6]]), .8, td.hairHi || shade(hair, .25));
      P.shape([ell(0, 8, 13.5, 13, 0)], hair, 1);
      for (const [y0, y1] of [[3, 1], [10, 8], [16, 15]]) P.line(curve([[-11, y0 + 1], [-1, y0 - 2], [10, y1 + 1]]), .7, td.hairHi || shade(hair, .25));   // the wound strands
      P.hl(curve([[-14, -14], [-8, -20], [2, -22]]), 1.1, 'rgba(255,255,255,.35)');
    } else if (up < 1) {
      // the in-between: the face tipping up, foreshortened; brows, shut-ish eyes and the nose tip in the crescent
      const hi = td.hairHi || shade(hair, .25);
      P.shape([ell(0, -7, 26, 33, 0)], skinC, 0);
      P.shape([ell(-26, 4, 6, 8, 0), ell(26, 4, 6, 8, 0)], skinC, 0);
      P.shape([ell(0, 12, 27, 23, 0)], hair, 0);
      P.shape([ell(0, 20, 12, 9.5, 0)], hair, 1);
      for (const sx of [-1, 1]) { P.line(curve([[sx * 15, -14], [sx * 9, -16.5], [sx * 3.5, -15]]), 1.1); P.line(curve([[sx * 14, -21], [sx * 9, -22.5], [sx * 4.5, -21]]), .9); }
      P.shape([ell(0, -31, 4.5, 4, 0)], shade(skinC, -.12), 0);
      P.line(seg([-5, -37], [5, -37]), .8);
      P.line(curve([[-14, -1], [0, -6], [14, -1]]), .7, hi);
    } else {
      // the face up to camera: the side rig's front head (her own face), chin toward the table (-y), the back of the
      // head behind it
      if (!TD_FACE) { const c = (typeof OffscreenCanvas !== 'undefined') ? new OffscreenCanvas(8, 8) : Object.assign(document.createElement('canvas'), { width: 8, height: 8 });
        const r = figure(c.getContext('2d'), ch, { x: 0, y: 0, scale: 1, pose: 'turnaround', drawing: 0, follow: false }); TD_FACE = { face: r.face, head: r.head }; }
      const kf = .86, F0 = TD_FACE.face, Hh = dist(TD_FACE.face, TD_FACE.head);
      P.shape([ell(0, 6, 28, 30, 0)], hair, 0);
      P.flush();
      g.save(); g.rotate(Math.PI); g.scale(kf, kf); g.translate(0, -4);
      g.beginPath(); g.ellipse(0, -Hh * .4, ch.head * .64, Hh * 1.36, 0, 0, TAU); g.clip();
      figure(g, ch, { x: -TD_FACE.head[0], y: -F0[1], scale: 1, pose: 'turnaround', drawing: 0, follow: false, expr: p.expr || hd.expr || 'deadpan' });
      g.restore();
    }
    g.restore();
    info.head = tp(hc); if (up >= .25) info.face = info.head;
    P.end(); g.restore();
    return info;
  }
  const rot2 = (v, a) => a ? rot(v, a) : v;
  // a hand seen from above, palm down: origin = the wrist, ang = the hand's direction, ts = the thumb's side (+1 = the
  // left of the direction of travel on screen). relax (fingers out, a little curled), grip (a fist, knuckle bumps; the
  // fork or the glass sits in it), open (fingers spread, the wave; q.palm shows the palm side)
  function tdHand(P, col, wr, ang, H, shape, ts, q) {
    q = q || {};
    const u = [Math.cos(ang), Math.sin(ang)], n = [-u[1] * ts, u[0] * ts];
    const at = (a, b) => add(wr, add(mul(u, a * H), mul(n, b * H)));
    const grip = shape === 'grip', open = shape === 'open', sp = q.splay || 1;
    const palm = blob([at(-.04, .15), at(.20, .20), at(.44, .19), at(.53, .08), at(.53, -.06), at(.46, -.19), at(.20, -.18), at(-.04, -.14)]);
    const F = [[.14, .35, .10], [.045, .38, .03], [-.05, .35, -.04], [-.14, .28, -.11]];   // [v at the knuckle, length, splay]
    const paths = [palm], seps = [];
    F.forEach(([v, L, a], i) => {
      const b = at(.47, v), r = .052 - .004 * i;
      if (grip) { paths.push(capsule(b, at(.57, v * 1.02), r * H, r * H * .95)); if (i) seps.push(seg(at(.50, v + .048), at(.58, v + .047))); return; }
      const ln = open ? L * 1.15 : L * .85, aa = (open ? a * 2.6 * sp : a);
      const d = [Math.cos(aa), Math.sin(aa)], tip = at(.47 + d[0] * ln, v + d[1] * ln);
      paths.push(capsule(b, tip, r * H, (r - .006) * H));
      if (i) seps.push(seg(at(.49, v + .048), at(.47 + d[0] * ln * .45, v + .048 + d[1] * ln * .45)));
    });
    const th = grip ? [at(.12, .17), at(.42, .21)] : open ? [at(.10, .17), at(.30, .45)] : [at(.12, .17), at(.36, .30)];
    paths.push(capsule(th[0], th[1], .07 * H, .055 * H));
    P.shape(paths, col, 1);
    if (open && q.palm) P.shape([blob([at(.06, .10), at(.40, .13), at(.42, -.13), at(.08, -.10)])], shade(col, .12), 0);
    for (const sp2 of seps) P.line(sp2, .6, shade(col, -.3));
    if (grip) P.line(curve([at(.40, .16), at(.47, .02), at(.44, -.16)]), .55, shade(col, -.25));   // the knuckle row
  }

  function drawings(pose, who) { const ch = who ? (typeof who === 'string' ? CAST[who] : who) : null; if (TDP[pose]) return TDP[pose].keys.length; const d = (ch && ch.dog ? DOGPOSES : POSES)[pose]; return d ? d.keys.length : 0; }
  function variant(id, changes) { return merge(CAST[id], changes); }

  W.POPP = { figure, hand, board, stride, drawings, variant, cast: CAST, ids: IDS, aliases: ALIASES, poses: Object.keys(POSES), dogPoses: Object.keys(DOGPOSES), PAL, HAND_SHAPES: Object.keys(GEST).concat(['fork', 'forkP']), FORK, _POSES: POSES,
    setPalette, mapColor: c => pc(c), editorialOf, get palette() { return PALETTE; },
    ep01: EP_IDS.slice(), EP01, shoeYellow,
    // v2 (rig v2): ones-aware timing. exposure(pose) = [{drawing, frames (at 24 fps), ones, hold}];
    // drawingAt(pose, t, offset) = {drawing, ones, frame, frames, done, total} for t seconds into the pose.
    exposure: (pose) => POSES[pose] ? exposureOf(POSES[pose]) : TDP[pose] ? exposureOf(TDP[pose]) : [],
    // rev 2: the shoe states a cast member can wear (opts.shoes / opts.feet), e.g. shoeStates('sam') -> [... 'socks']
    shoeStates: (id) => { const c = CAST[ALIASES[id] || id]; return c && c.shoeStates ? Object.keys(c.shoeStates) : []; },
    drawingAt: (pose, t, offset) => POSES[pose] ? drawingAt(POSES[pose], t, offset) : TDP[pose] ? drawingAt(TDP[pose], t, offset) : null,
    // Ep01 full production: diners from directly above (§3-4), see the header
    topdown, tdPoses: TD_NAMES.slice(),
    // Ep01 full production: per-drawing shoe state without drawing anything. feetAt('shoe_on_v3', d) = {B, F, pair}:
    // what each foot wears ('socks' | 'battered_half' | 'battered' ...; null = the cast default) and which of the waiting
    // pair are still on the floor ('BF' | 'B' | ''; B = World's far shoe, F = the near one). A page that draws the pair
    // itself (POPW wardrobe battered: 'resting') hides each floor shoe whose letter is missing from pair.
    feetAt: (pose, d) => { const def = POSES[pose]; if (!def || !def.keys) return null; const k = def.keys[clamp(d | 0, 0, def.keys.length - 1)], f = k.feet || {};
      return { B: f.B || null, F: f.F || null, pair: k.pair != null ? k.pair : null }; },
    v2: V2_NAMES.slice() };
})(typeof window !== 'undefined' ? window : globalThis);
