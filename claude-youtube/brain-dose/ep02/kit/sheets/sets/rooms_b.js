'use strict';
window.SHEET = function (S) {
  const { panel, person, page, text, g, K, TOK, SC } = S;
  const C = POPP.ep02;
  page('EP02 SETS 3/5: BUNK ROOM  +  FAMILY KITCHEN  +  THE MACHINE\'S SPACE  +  THE DESK', 'K.bunkRoom, K.familyKitchen, K.machineSpace, K.desk; the sisters in the bunks, the family round the table and Nora by day are the cast kits\' own');
  const X = [40, 870, 1700], W = 820, w = 400, Y0 = 96, ys = [612, 888, 1164];
  const sx = (c, i) => X[c] + (i % 2) * (w + 20), sy = i => ys[Math.floor(i / 2)];
  // ---- bunk room
  const sleepers = (g, r) => { const t = r.anchors.top; C.noraBunk(g, { x: t.head.x, y: t.head.y, scale: t.s }); C.ellieBunk(g, { room: r.anchors }); };
  panel(X[0], Y0, W, { set: 'bunkRoom', cam: 'full', cast: sleepers, title: 'bunkRoom: full' });
  ['wide', 'slats', 'heel', 'hand', 'top'].forEach((c, i) => panel(sx(0, i), sy(i), w, { set: 'bunkRoom', cam: c, cast: sleepers, title: c, size: 17 }));
  panel(sx(0, 5), sy(5), w, { set: 'bunkRoom', cam: 'under', opts: { view: 'below' }, title: 'view: \'below\' (from her pillow, looking up)', size: 17 });
  // ---- family kitchen
  const cake = K.has('cake') ? { cake: K.cake } : null;
  const fam = (g, r) => {
    C.crowd(g, Object.assign({ kind: 'family', variant: 0 }, r.anchors.group, cake));   // D2: the plain call
    person(r.anchors.nora, { label: 'nora28', extra: { wear: 'day' } });
  };
  // the same in the closer cams; hand: Family's cameraHand 0.7 of the way along anchors.handIn (row 25), holding Research's camera
  const famq = (v, hand) => (g, r) => {
    C.crowd(g, Object.assign({ kind: 'family', variant: v }, r.anchors.group, cake)); person(r.anchors.nora, { extra: { wear: 'day' } });
    if (hand) { const hi = r.anchors.handIn; C.cameraHand(g, { x: hi.x + (hi.to.x - hi.x) * .7, y: hi.y + (hi.to.y - hi.y) * .7, s: 46 * r.scale, from: 'left', camera: K.has('camera') ? K.camera : undefined, lw: K.LW * r.scale }); }
  };
  panel(X[1], Y0, W, { set: 'familyKitchen', cam: 'wide', cast: fam, title: 'familyKitchen: wide (variant 0); the table is drawn by front()' });
  panel(sx(1, 0), sy(0), w, { set: 'familyKitchen', cam: 'nora', cast: famq(0, true), title: 'nora (a hand reaches in from the left edge)', size: 17 });
  panel(sx(1, 1), sy(1), w, { set: 'familyKitchen', cam: 'table', cast: famq(0), title: 'table', size: 17 });
  panel(sx(1, 2), sy(2), w, { set: 'familyKitchen', cam: 'wide', opts: { variant: 1 }, cast: famq(1), title: 'variant: 1', size: 17 });
  panel(sx(1, 3), sy(3), w, { set: 'familyKitchen', cam: 'wide', opts: { variant: 2 }, cast: famq(2), title: 'variant: 2', size: 17 });
  panel(sx(1, 4), sy(4), w, { set: 'familyKitchen', cam: 'cake', cast: famq(0), title: 'cake', size: 17 });
  panel(sx(1, 5), sy(5), w, { set: 'familyKitchen', cam: 'aside', cast: (g, r) => person(r.anchors.steps[3], { extra: { wear: 'day' } }), title: 'aside (steps[3])', size: 17 });
  // ---- the machine's space
  const mach = (at, mo) => (g, r) => {
    const a = r.anchors[at], k = r.scale, s = 3.6 * k;
    let ok = false;
    if (K.has('machine')) { try { K.machine(g, a.x, a.y, s, Object.assign({ lw: K.LW * k }, typeof mo === 'function' ? mo(r) : mo)); ok = true; } catch (e) { ok = false; } }
    if (!ok) { g.save(); g.setLineDash([10 * k, 8 * k]); g.lineWidth = 2.5 * k; g.strokeStyle = TOK.paper; g.strokeRect(a.x - 52 * s, a.y - 104 * s, 104 * s, 104 * s); g.restore(); }
  };
  const tuck = r => ({ arm: 'tuck', from: 'offer', u: 1, to: r.anchors.underCounter });
  panel(X[2], Y0, W, { set: 'machineSpace', cam: 'wide', cast: mach('machine'), front: false, title: 'machineSpace: wide (Machine\'s prop at s 3.6 on anchors.machine)' });
  panel(sx(2, 0), sy(0), w, { set: 'machineSpace', cam: 'machine', cast: mach('machine', tuck), title: 'machine: tuck to underCounter, then front()', size: 17 });
  panel(sx(2, 1), sy(1), w, { set: 'machineSpace', cam: 'slot', cast: mach('machine'), front: false, title: 'slot (the lip a ticket tucks under)', size: 17 });
  panel(sx(2, 2), sy(2), w, { set: 'machineSpace', cam: 'aside', cast: mach('aside'), front: false, title: 'aside (anchors.aside; console in the niche)', size: 17 });
  panel(sx(2, 3), sy(3), w, { set: 'machineSpace', cam: 'wide', opts: { niche: false }, front: false, title: 'niche: false (bare, for the six notes)', size: 17 });
  // ---- the desk prop
  const dx = sx(2, 4), dy = sy(4), dw = 2 * w + 20, dh = 225;
  g.fillStyle = TOK.moss; g.fillRect(dx, dy, dw, dh); g.strokeStyle = TOK.ink; g.lineWidth = 2; g.strokeRect(dx, dy, dw, dh);
  text('K.desk(g, x, y, s, {part, facing}): all / part back / part front on moss; facing -1 on night', dx, dy - 10, 17, TOK.ink, 700);
  g.fillStyle = TOK.night; g.fillRect(dx + dw * 0.72, dy, dw * 0.28, dh);
  const s = 0.74, fy = dy + dh - 22;
  K.desk(g, dx + 120, fy, s, {}); K.desk(g, dx + 330, fy, s, { part: 'back' }); K.desk(g, dx + 440, fy, s, { part: 'front' }); K.desk(g, dx + 730, fy, s, { facing: -1 });
};
