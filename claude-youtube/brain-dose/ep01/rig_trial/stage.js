// Rig trial: the shared stage. One set of numbers for both rigs: the page reads window.STAGE, build_sam_sif.py
// parses the JSON between the STAGE markers. The stage itself (wall, floor, dresser, shoebox) is drawn once by
// reach_page.html (mode 'stage') and imported into the .sif as a picture, so all three panels share one backdrop.
// STAGE-BEGIN
window.STAGE = {
  "w": 1920, "h": 1080, "fps": 24,
  "x": 560, "floor": 960, "scale": 1.25,
  "span": [0, 3.0],
  "wall": "#e2e5ea", "floorCol": "#d3cfc4", "ink": "#16121a",
  "dresser": { "x0": 1388, "x1": 1760, "top": 482 },
  "box": { "x0": 1405, "x1": 1615, "h": 112 }
};
// STAGE-END
