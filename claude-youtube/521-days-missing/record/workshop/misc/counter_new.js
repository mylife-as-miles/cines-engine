// ---------- the day counter ----------
// Each column is a drum: the figures 0-9 one pitch apart, seen through a window whose top and bottom are feathered (a
// gradient, so a turning column never shows an edge or a box). A turning drum's figures pass at half ink with a motion
// blur along their travel of at most 0.18 of the figure size (half a frame's travel: a 180-degree shutter), so a passing
// figure stays faintly legible, like a clock turning, never a smear; a landing column eases out onto its true figure,
// which comes up to full ink as it stops. Turning, the drums run at 8-11 figures a second, under half a figure a frame,
// so at 24 fps the eye reads the direction, and at different speeds, so the columns never line up into a number while
// they turn: the counter settles only on its beats.
const VMAX = [10.6, 9.7, 8.9, 8.3];                 // figures a second, ones column first (columns never lock)
const SPIN_INK = gn('si', 0.5);                     // a turning figure's ink, against a landed one's 1
const ST = 0.06;                                    // the columns' stagger, right to left
const DIGF = document.createElement('canvas');
// one column, drawn into the digit layer d: figure k sits (k - ph) pitches under the baseline y, so ph rising turns the
// drum up (the next figure rising from under the window) and falling turns it down. a: ink; blurPx: the motion blur.
// A column at rest draws its one figure only.
function drum(d, cx, cw, y, size, pitch, ph, a, blurPx, still) {
  if (a <= 0.004) return;
  const n = blurPx > 1.5 ? Math.min(26, Math.ceil(blurPx / 1.5)) : 1;
  const ak = n > 1 ? 1 - Math.pow(1 - Math.min(0.995, a), 1 / n) : a;   // n copies that overlap add up to a
  const k0 = still ? Math.round(ph) : Math.floor(ph) - 1, k1 = still ? k0 : Math.floor(ph) + 2;
  for (let k = k0; k <= k1; k++) {
    const dy = (k - ph) * pitch; if (Math.abs(dy) > pitch * 1.3) continue;
    const s = String(((k % 10) + 10) % 10), wd = d.measureText(s).width;
    d.globalAlpha = ak;
    for (let i = 0; i < n; i++) d.fillText(s, cx + (cw - wd) / 2, y + dy + (n > 1 ? (i / (n - 1) - 0.5) * blurPx : 0));
  }
}
// the digit layer onto the frame through the window: full from 0.76 of the size above the baseline to just under it,
// feathered smoothly to nothing 0.26 above and 0.2 below that, so a figure rises out of the dark, not out of a slot
function digitComposite(ctx, y, size) {
  const d = DIGF.getContext('2d');
  d.globalAlpha = 1; d.globalCompositeOperation = 'destination-in';
  const top = y - size * 1.02, a1 = y - size * 0.76, b1 = y + size * 0.015, bot = y + size * 0.22, L = bot - top;
  const gr = d.createLinearGradient(0, top, 0, bot);
  for (let i = 0; i <= 6; i++) { const u = i / 6; gr.addColorStop((a1 - top) / L * u, `rgba(0,0,0,${sm(u).toFixed(4)})`); }
  for (let i = 0; i <= 6; i++) { const u = i / 6; gr.addColorStop((b1 - top + (bot - b1) * u) / L, `rgba(0,0,0,${(1 - sm(u)).toFixed(4)})`); }
  d.fillStyle = gr; d.fillRect(0, 0, W, H);
  d.globalCompositeOperation = 'source-over';
  ctx.save(); ctx.globalAlpha = 1; ctx.filter = 'none'; ctx.drawImage(DIGF, 0, 0); ctx.restore();
}
function COUNTER(ctx, t, over) {
  const to = over.to != null ? over.to : Math.round(gn('to', 521));
  const unit = over.unit != null ? over.unit : g('unit', P.has('unit') ? '' : 'DAYS MISSING');
  const size = gn('size', 210), sU = Math.max(44, Math.round(size * 0.23)), pos = g('pos', 'c');
  const enter = g('enter', has('land') ? 'roll' : 'rise');
  const t0 = gn('t0', enter === 'spin' ? 0.1 : 0.15), land = gn('land', 1.2), run = Math.max(0.2, gn('run', 0.55));
  const down = gn('down', Infinity), empty = gn('empty', Infinity), lift = gn('lift', Infinity);
  const NUM = { fam: B ? SERIF : SANS, w: gn('nw', 560), track: 0 };
  const digits = String(to).split(''), nc = digits.length;
  font(ctx, NUM, size);
  const cw = Math.max(...'0123456789'.split('').map(d => ctx.measureText(d).width)), gap = size * gn('tr', 0.0);
  const numW = nc * cw + (nc - 1) * gap;
  const uw = unit ? unit.split(' ') : [];
  const wU = unit ? wid(ctx, unit, CAPS, sU) : 0, gU = size * 0.22;
  const hBlock = size * 0.70 + (unit ? gU + sU * CAP : 0);
  const L = place(pos, Math.max(numW, wU), hBlock);
  const wB = Math.max(numW, wU);
  shade(ctx, L.x + wB / 2, L.y + hBlock / 2, wB, hBlock, envOf(t));
  ctx.textBaseline = 'alphabetic';
  // the number's cells; a left-set counter starts its first digit's ink on the margin
  font(ctx, NUM, size);
  const d0w = ctx.measureText(digits[0]).width, d0l = ctx.measureText(digits[0]).actualBoundingBoxLeft;
  const nx = L.align === 'l' ? L.x - (cw - d0w) / 2 + d0l : L.align === 'r' ? L.x + wB - numW : L.x + (wB - numW) / 2;
  const y = L.y + size * 0.70, pitch = size * 1.05;
  const qN = qOf(t, 1, 2);
  if (DIGF.width !== W) { DIGF.width = W; DIGF.height = H; }
  const dg = DIGF.getContext('2d'); dg.setTransform(1, 0, 0, 1, 0, 0); dg.clearRect(0, 0, W, H); dg.globalCompositeOperation = 'source-over';
  font(dg, NUM, size); dg.fillStyle = INK(0.96); dg.textBaseline = 'alphabetic';   // the one cold white of all the type
  digits.forEach((dch, i) => {
    const j = nc - 1 - i;                         // column from the right: 0 is the ones
    const cx = nx + i * (cw + gap), v = VMAX[j % 4], tgt = +dch;
    let ph = tgt, vel = 0, a = 1, off = 0;        // vel: figures a second, signed (up positive)
    // 1. the entrance
    if (enter === 'rise') {
      const p = ramp(t, t0 + i * 0.07, t0 + i * 0.07 + 0.75), e = ENTER(p);
      a = cl(p * 2.2); off = (1 - e) * size * 0.9;
    } else if (enter === 'roll' || enter === 'spin') {
      // every column turns for `run`, starting 0.06 s after the one to its right; the last (the left) lands on `land`
      const s0 = (enter === 'spin' ? t0 : land - run - (nc - 1) * ST) + j * ST;
      const vis = sm(ramp(t, s0, s0 + Math.min(0.22, run * 0.45)));       // it turns in from blank, already at speed
      if (enter === 'spin') { ph = (t - s0) * v + j * 3.7 + 0.35; vel = v; a = vis * SPIN_INK; }
      else {
        // the landing eases out over D: speed v at its start, falling as the square of the time left, to rest on the
        // true figure, which brightens to full ink as the drum stops
        const LJ = s0 + run, D = Math.min(run * 0.7, 0.4);
        if (t >= LJ) { ph = tgt; vel = 0; }
        else if (t >= LJ - D) { const u = (LJ - t) / D; ph = tgt - v * D * u * u * u / 3; vel = v * u * u; }
        else { ph = tgt - v * D / 3 - v * (LJ - D - t); vel = v; }
        a = vis * lerp(1, SPIN_INK, vel / v);
      }
    }
    // 2. the roll down: the drum turns backwards, gathering speed over 0.45 s, the ones first
    if (t >= down) {
      const Dj = down + j * 0.07, Da = 0.45;
      if (t > Dj) {
        const u = Math.min(1, (t - Dj) / Da), more = Math.max(0, t - Dj - Da);
        ph -= v * Da * u * u * u / 3 + v * more; vel = -v * u * u;
        a *= lerp(1, SPIN_INK, u * u);
      }
    }
    // 3. emptying: the turning drums fade while still at speed, the left column first
    if (empty < Infinity) { const Ej = empty - (nc - 1 - i) * 0.12; a *= 1 - sm(ramp(t, Ej - 0.5, Ej)); if (t >= Ej) a = 0; }
    // 4. leaving (out): whatever is showing sinks under the window, the ones first
    if (qN > 0) { const q = ramp(qN, j * 0.08, 1); off += iQuad(q) * size * 0.9; a *= cl((1 - q) * 3); }
    const blurPx = Math.min(0.18 * size, Math.abs(vel) * pitch / FPS * 0.5);
    drum(dg, cx, cw, y + off, size, pitch, ph, a, blurPx, vel === 0 && Math.abs(ph - Math.round(ph)) < 1e-6);
  });
  digitComposite(ctx, y, size);
