'use strict';
window.SHEET = function (S) {
  const { panel, page } = S;
  page('EP02 SETS 4/5: ANCHORS AND MARKS (K.setGuides over each set at cams.wide)', 'white = anchors, burnt = seats (with their floor) and floorY, blue = marks; dashed burnt = caption band; dashed white = title safe');
  const X = [40, 870, 1700], W = 820, Y = [96, 760], G = { size: 30 };
  panel(X[0], Y[0], W, { set: 'bedroom', cam: 'wide', opts: { desks: 9 }, guides: G, title: 'bedroom (desks: 9)' });
  panel(X[1], Y[0], W, { set: 'classroom', cam: 'wide', guides: G, title: 'classroom' });
  panel(X[2], Y[0], W, { set: 'ellieKitchen', cam: 'wide', guides: G, title: 'ellieKitchen' });
  panel(X[0], Y[1], W, { set: 'bunkRoom', cam: 'full', guides: G, title: 'bunkRoom' });
  panel(X[1], Y[1], W, { set: 'familyKitchen', cam: 'wide', guides: G, title: 'familyKitchen' });
  panel(X[2], Y[1], W, { set: 'machineSpace', cam: 'wide', guides: G, title: 'machineSpace' });
};
