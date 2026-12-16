'use strict';
window.SHEET = function (S) {
  const { panel, sam, page, SC } = S;
  page('EP02 SETS 2/5: THE CLASSROOM (K.classroom)  +  ELLIE\'S KITCHEN, 2 A.M. (K.ellieKitchen)', 'every figure is a stand-in (the shared rig\'s sam, scaled to the height the furniture was sized for)');
  const kid = (g, d) => { sam(d.seat, { pose: 'sit_table', label: d.boy ? 'the boy' : false, extra: { scale: d.fs * SC.boy, table: { top: d.top.y } } }); };
  const n12 = (g, r) => sam(r.anchors.front, { who: 'nora12', label: 'stand-in, nora12 height' });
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
  const el = (g, r) => sam(r.anchors.ellie, { label: 'stand-in' });
  const elq = (g, r) => sam(r.anchors.ellie, { label: false });
  panel(1300, 96, 1220, { set: 'ellieKitchen', cam: 'wide', cast: el, title: 'ellieKitchen: wide' });
  panel(1300, y1, w, { set: 'ellieKitchen', cam: 'ellie', cast: elq, title: 'ellie', size: 17 });
  panel(1714, y1, w, { set: 'ellieKitchen', cam: 'close', cast: elq, title: 'close', size: 17 });
  panel(2128, y1, w, { set: 'ellieKitchen', cam: 'hands', cast: elq, title: 'hands', size: 17 });
  panel(1300, y2, 480, { set: 'ellieKitchen', cam: 'wide', cast: elq, title: 'at 480 px wide', note: false, size: 17 });
  panel(1820, y2, 480, { set: 'classroom', cam: 'wide', opts: { sitter: (g, d) => { sam(d.seat, { pose: 'sit_table', label: false, extra: { scale: d.fs * SC.boy, table: { top: d.top.y } } }); } }, cast: (g, r) => sam(r.anchors.front, { who: 'nora12', label: false }), title: 'classroom at 480 px wide', note: false, size: 17 });
};
