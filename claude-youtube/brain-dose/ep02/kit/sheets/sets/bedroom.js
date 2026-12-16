'use strict';
window.SHEET = function (S) {
  const { panel, person, page, text, TOK } = S;
  const C = POPP.ep02, sitters = C.classSitter({ look: 1 });
  page('EP02 SETS 1/5: NORA\'S BEDROOM, 2 A.M.  (K.bedroom)', 'Nora (kit/nora.js) and the class (kit/family.js) on the set\'s anchors; the phone, the stand\'s head and the machine are Machine\'s props, looked up at call time');
  const onChair = (g, r) => person(r.anchors.chair, { pose: 'e2_n28_chair', label: 'nora28' });
  // the master
  panel(40, 96, 1600, { set: 'bedroom', cam: 'wide', title: 'the master: "One chair. One person."', cast: onChair });
  // the 480 px test
  panel(1680, 96, 480, { set: 'bedroom', cam: 'wide', title: 'the same at 480 px wide', cast: (g, r) => person(r.anchors.chair, { pose: 'e2_n28_chair' }), note: false });
  panel(2200, 96, 320, { set: 'bedroom', cam: 'wide', title: 'at 320', cast: (g, r) => person(r.anchors.chair, { pose: 'e2_n28_chair' }), note: false });
  // close framings
  const cw = 410, cx = [1680, 2110], cy = [430, 716];
  const withMachine = (g, r) => {
    const a = r.anchors.bedside, k = r.scale;
    if (S.K.has('machine')) { try { S.K.machine(g, a.x, a.y, 1.15 * k, { facing: -1, lw: S.K.LW * k }); } catch (e) { /* Machine's prop is still in the works */ } }
    person(r.anchors.chair, { pose: 'e2_n28_chair' });
  };
  panel(cx[0], cy[0], cw, { set: 'bedroom', cam: 'nora', title: 'nora (Machine\'s prop at s 1.15 on anchors.bedside)', cast: withMachine, size: 17 });
  panel(cx[1], cy[0], cw, { set: 'bedroom', cam: 'close', title: 'close', cast: (g, r) => person(r.anchors.chair, { pose: 'e2_n28_chair' }), size: 17 });
  panel(cx[0], cy[1], cw, { set: 'bedroom', cam: 'slats', title: 'slats (row 7, the tooth gap)', size: 17 });
  panel(cx[1], cy[1], cw, { set: 'bedroom', cam: 'gap', title: 'gap', size: 17 });
  // the states
  const w = 488, y = 1120, xs = [40, 548, 1056, 1564, 2072];
  const kid = sitters;   // Family's class at the desks (the boy at his)
  panel(xs[0], y, w, { set: 'bedroom', cam: 'behind', opts: { desks: 1 }, title: 'desks: 1  (row 3, the boy\'s desk)', cast: onChair, size: 17 });
  panel(xs[1], y, w, { set: 'bedroom', cam: 'wide', opts: { desks: 9, sitter: kid }, title: 'desks: 9 + sitter callback (row 5)', cast: onChair, size: 17 });
  panel(xs[2], y, w, { set: 'bedroom', cam: 'wide', opts: { desks: 9, retract: 0.55 }, title: 'retract: 0.55 (row 35)', cast: onChair, size: 17 });
  panel(xs[3], y, w, { set: 'bedroom', cam: 'wide', opts: { bus: 0.45 }, title: 'bus: 0.45 (row 36)', cast: onChair, size: 17 });
  panel(xs[4], y, w, { set: 'bedroom', cam: 'bed', opts: { phone: 'pillow' }, title: 'phone: \'pillow\', marks.bed (final take)', cast: (g, r) => person(r.anchors.bedSeat, { pose: 'e2_n28_bed', label: 'nora28' }), size: 17 });
};
