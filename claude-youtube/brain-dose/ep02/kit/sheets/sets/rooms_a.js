'use strict';
window.SHEET = function (S) {
  const { panel, person, page, SC } = S;
  const C = POPP.ep02;
  page('EP02 SETS 2/5: THE CLASSROOM (K.classroom)  +  ELLIE\'S KITCHEN, 2 A.M. (K.ellieKitchen)', 'Nora at twelve (kit/nora.js), the class and Ellie (kit/family.js), on the sets\' own marks and desks');
  const kid = C.classSitter({ look: 1 });   // Family's class at every desk, the boy at his
  const n12 = (g, r) => person(r.anchors.front, { who: 'nora12', label: 'nora12' });
  const both = (g, r) => { n12(g, r); };
  // classroom
  panel(40, 96, 1220, { set: 'classroom', cam: 'wide', opts: { sitter: kid }, cast: both, title: 'classroom: wide, the class through opts.sitter' });
  const w = 392, y1 = 850, y2 = 1140;
  panel(40, y1, w, { set: 'classroom', cam: 'front', opts: { sitter: kid }, cast: n12, title: 'front', size: 17 });
  panel(454, y1, w, { set: 'classroom', cam: 'boy', opts: { sitter: kid }, title: 'boy (second row)', size: 17 });
  panel(868, y1, w, { set: 'classroom', cam: 'class', opts: { sitter: kid }, title: 'class', size: 17 });
  panel(40, y2, w, { set: 'classroom', cam: 'wide', title: 'empty (no sitter): desks drawn whole', size: 17 });
  panel(454, y2, w, { set: 'classroom', cam: 'row2', opts: { sitter: kid }, title: 'row2', size: 17 });
  panel(868, y2, w, { set: 'classroom', cam: 'wide', opts: { desks: 5.5 }, cast: n12, title: 'desks: 5.5 (they can slide in)', size: 17 });
  // Ellie's kitchen
  const el = (g, r) => person(r.anchors.ellie, { who: 'ellie', label: 'ellie' });
  const elq = (g, r) => person(r.anchors.ellie, { who: 'ellie' });
  panel(1300, 96, 1220, { set: 'ellieKitchen', cam: 'wide', cast: el, title: 'ellieKitchen: wide' });
  panel(1300, y1, w, { set: 'ellieKitchen', cam: 'ellie', cast: elq, title: 'ellie', size: 17 });
  panel(1714, y1, w, { set: 'ellieKitchen', cam: 'close', cast: elq, title: 'close', size: 17 });
  panel(2128, y1, w, { set: 'ellieKitchen', cam: 'hands', cast: elq, title: 'hands', size: 17 });
  panel(1300, y2, 480, { set: 'ellieKitchen', cam: 'wide', cast: elq, title: 'at 480 px wide', note: false, size: 17 });
  panel(1820, y2, 480, { set: 'classroom', cam: 'wide', opts: { sitter: kid }, cast: (g, r) => person(r.anchors.front, { who: 'nora12' }), title: 'classroom at 480 px wide', note: false, size: 17 });
};
