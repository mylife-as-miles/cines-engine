/* Sets sheets: shared helpers. A sheet page sets window.SHEET = (S) => {...} and loads this file last.
 * Every person on these sheets is Episode 02's own cast (kit/nora.js, kit/family.js), drawn on the set's own marks,
 * seats and desks at the scale the set gives: the shared rig's default figure is never drawn here. */
(function () {
  'use strict';
  const K = POPW.ep02, TOK = K.TOK, FW = 1920, FH = 1080, SC = POPP.ep02.SCALE;
  const cv = document.getElementById('c'), g = cv.getContext('2d');
  const FONT = '"Lato", "Inter", Arial, sans-serif';
  // the act pages' camera: centre set point (px, py) at zoom z, kept inside the 1920x1080 set (EP.frameIn)
  function camOf(c) {
    c = c || { px: 960, py: 540, z: 1 }; const z = c.z || 1;
    return { x: Math.min(0, Math.max(FW - FW * z, 960 - c.px * z)), y: Math.min(0, Math.max(FH - FH * z, 540 - c.py * z)), scale: z };
  }
  function text(s, x, y, size, colour, weight, align) { g.save(); g.font = `${weight || 700} ${size}px ${FONT}`; g.fillStyle = colour || TOK.ink; g.textAlign = align || 'left'; g.textBaseline = 'alphabetic'; g.fillText(s, x, y); g.restore(); }
  // one framed view of a set. o: {set, opts, cam (name | {px,py,z}), cast(g, res, S), front: false (skip res.front()), guides, title, note}
  function panel(X, Y, W, o) {
    const s = W / FW, H = W * 9 / 16, fn = K[o.set];
    const camDef = typeof o.cam === 'string' ? fn.cams[o.cam] : o.cam, c = camOf(camDef);
    g.save(); g.beginPath(); g.rect(X, Y, W, H); g.clip(); g.translate(X, Y); g.scale(s, s);
    const res = fn(g, Object.assign({}, o.opts || {}, { x: c.x, y: c.y, scale: c.scale, lw: K.LW * c.scale }));
    if (o.cast) o.cast(g, res, API);
    if (o.front !== false) res.front();
    if (o.guides) K.setGuides(g, res, typeof o.guides === 'object' ? o.guides : {});
    if (o.over) o.over(g, res, API);
    g.restore();
    g.save(); g.strokeStyle = TOK.ink; g.lineWidth = 2; g.strokeRect(X, Y, W, H); g.restore();
    const camTxt = typeof o.cam === 'string' ? `cams.${o.cam} {px ${camDef.px}, py ${camDef.py}, z ${camDef.z}}` : camDef ? `{px ${camDef.px}, py ${camDef.py}, z ${camDef.z}}` : 'cams.wide';
    if (o.title) text(o.title, X, Y - 10, o.size || 20, TOK.ink, 700);
    if (o.note !== false) text((o.note ? o.note + '   ' : '') + camTxt, X + W, Y + H + 18, 14, TOK.soft, 400, 'right');
    return res;
  }
  // a person of Episode 02's own cast on a mark or a seat anchor (page px, as the set returned it): POPP.ep02.figure(who)
  // at the mark's own s (the children are built small: no extra factor). who 'nora28' (default) | 'nora12' | 'nora10' |
  // 'ellie' | 'ellie6' | 'boy'; a seat (a.floor given) needs a seated pose (e.g. 'e2_n28_chair', 'e2_n28_bed').
  function person(a, o) {
    o = o || {}; const who = o.who || 'nora28', seated = a.floor != null, facing = o.facing || a.facing || 1;
    const scale = a.s || a.fs || SC.adult;
    const opts = Object.assign({ scale, facing, drawing: o.drawing == null ? 0 : o.drawing }, o.pose ? { pose: o.pose } : null, o.extra || {});
    if (seated) opts.seat = { x: a.x, y: a.y, floor: a.floor, facing }; else { opts.x = a.x; opts.y = a.y; }
    const info = POPP.ep02.figure(g, who, opts);
    if (o.label) {
      const k = scale / SC.adult, s = o.label === true ? who : o.label;
      const tx = a.x + (seated ? 70 * k * facing : 0), ty = (info && info.top != null ? info.top : (seated ? a.y - 300 * k : a.y - 590 * k)) - 22 * k;
      g.save(); g.font = `700 ${Math.max(11, 17 * k)}px ${FONT}`; g.textAlign = 'center'; const w = g.measureText(s).width + 12 * k;
      g.fillStyle = TOK.paper; g.fillRect(tx - w / 2, ty - 15 * k, w, 21 * k); g.fillStyle = TOK.ink; g.fillText(s, tx, ty + 1 * k); g.restore();
    }
    return info;
  }
  // a lying stand-in: a dashed capsule of the right length on a mattress line (head at the pillow end)
  function lying(a, lenPx, label, k) {
    k = k || 1; const x0 = a.head ? a.head.x - 40 * k : a.x0, y = a.y, hgt = 58 * k;
    g.save(); g.setLineDash([8 * k, 6 * k]); g.lineWidth = 2.5 * k; g.strokeStyle = TOK.paper; g.fillStyle = 'rgba(250,246,236,0.18)';
    g.beginPath(); g.roundRect(x0, y - hgt, lenPx, hgt, hgt / 2); g.fill(); g.stroke();
    g.beginPath(); g.arc(x0 + 36 * k, y - hgt * 0.55, 30 * k, 0, Math.PI * 2); g.fill(); g.stroke(); g.setLineDash([]);
    g.font = `700 ${15 * k}px ${FONT}`; g.fillStyle = TOK.paper; g.textAlign = 'left'; g.fillText(label, x0 + 96 * k, y - hgt * 0.36);
    g.restore();
  }
  function page(title, sub) {
    g.fillStyle = TOK.paper; g.fillRect(0, 0, cv.width, cv.height);
    text(title, 40, 50, 30, TOK.ink, 900);
    if (sub) text(sub, cv.width - 40, 50, 16, TOK.soft, 400, 'right');
  }
  const API = { g, K, TOK, SC, FW, FH, camOf, panel, person, lying, text, page };
  window.SETSHEET = API;
  (async function () {
    try {
      if (POPW.ready) await POPW.ready;
      POPW.setPalette('editorial');
      await window.SHEET(API);
    } catch (e) { console.error(e); g.fillStyle = '#000'; g.font = '30px monospace'; g.fillText('ERROR ' + (e && e.stack || e), 40, 120); window.SHEET_ERROR = String(e && e.stack || e); }
    window.FRAME_READY = true;
  })();
})();
