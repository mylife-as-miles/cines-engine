/* SHEET: the shared page frame for the Brain Dose Episode 01 production bible.
 * Every bible sheet uses it, so the nine sheets read as one document. The frame echoes the author's locked
 * script PDF: a forest-green "BRAIN DOSE" wordmark with an ochre underline, plum kickers, warm paper.
 *
 * Load after the kits (they live in the Pop Test folder):
 *   <canvas id="c" width="2560" height="1440"></canvas>
 *   <script src="../../../../pop-test/kit/pop_world.js"></script>
 *   <script src="../../../../pop-test/kit/pop_people.js"></script>
 *   <script src="../sheet.js"></script>
 *
 *   await SHEET.ready();                      // editorial palette in both kits, fonts loaded
 *   const R = SHEET.frame(g, {no: 1, kicker: 'Character reference', title: 'Sam', sub: 'one line'});
 *                                             // draws paper, header and footer; returns the content box {x, y, w, h}
 *   SHEET.panel(g, x, y, w, h, {fill, label, labelColour})   // a flat panel with a small caps label top-left
 *   SHEET.tag(g, text, x, y, {colour, size, align})            // small caps label
 *   SHEET.text(g, text, x, y, w, {size, weight, colour, lh})   // wrapped text; returns the y below it
 *   SHEET.notes(g, x, y, w, items, {head, size, colour})       // a bulleted notes block; returns the y below it
 *   SHEET.swatch(g, x, y, hex, name, role, {w, h})             // a colour chip with its name and role
 *   SHEET.arrow(g, x1, y1, x2, y2, {colour, lw})               // a callout line ending in a small dot
 *   SHEET.done()                                               // sets window.FRAME_READY
 *
 * Render: node ../../../pop-test/tools/shoot.js pages/NN_name.html sheets/NN_name.png 2560 1440 600
 * (run from claude-youtube/brain-dose/ep01/bible/)
 */
(function (root) {
  'use strict';
  const W = 2560, H = 1440, M = 88;
  const SANS = 'Inter, "Helvetica Neue", Arial, sans-serif';
  const T = {   // tokens: the editorial palette, plus paper
    paper: '#FAF6EC', ink: '#1B1820', forest: '#23432F', plum: '#7B5E8C', ochre: '#D8A84E',
    cream: '#F3E6C8', rule: '#D9D1BF', soft: '#6B6470',
  };
  const TOTAL = 9;

  function ls(g, px) { if ('letterSpacing' in g) g.letterSpacing = px + 'px'; }
  function font(g, size, weight) { g.font = `${weight || 400} ${size}px ${SANS}`; }

  async function ready() {
    if (root.POPP && POPP.setPalette) POPP.setPalette('editorial');
    if (root.POPW && POPW.setPalette) POPW.setPalette('editorial');
    try { if (root.POPW) await POPW.ready; } catch (e) { /* fonts optional */ }
    try { await document.fonts.load(`800 40px Inter`); await document.fonts.load(`400 40px Inter`); } catch (e) {}
  }

  function frame(g, o) {
    o = o || {};
    g.save();
    g.fillStyle = o.paper || T.paper; g.fillRect(0, 0, W, H);
    // header: wordmark, underline, running head
    g.textBaseline = 'alphabetic'; g.textAlign = 'left'; g.fillStyle = T.forest; font(g, 34, 800); ls(g, 1);
    g.fillText('BRAIN DOSE', M, 92);
    g.fillStyle = T.ochre; g.fillRect(M, 108, 128, 6);
    g.textAlign = 'right'; g.fillStyle = T.forest; font(g, 20, 700); ls(g, 2);
    g.fillText('EPISODE 01 / PRODUCTION BIBLE', W - M, 90);
    g.fillStyle = T.rule; g.fillRect(M, 130, W - 2 * M, 2);
    // kicker + title + sub
    const no = String(o.no || 0).padStart(2, '0');
    g.textAlign = 'left'; g.fillStyle = T.plum; font(g, 22, 700); ls(g, 2);
    g.fillText(`${no} / ${String(TOTAL).padStart(2, '0')}  ·  ${(o.kicker || '').toUpperCase()}`, M, 180);
    ls(g, 0); g.fillStyle = T.forest; font(g, 62, 800);
    g.fillText(o.title || '', M, 246);
    if (o.sub) {
      const tw = g.measureText(o.title || '').width;
      g.fillStyle = T.soft; font(g, 26, 400); g.fillText(o.sub, M + tw + 32, 244);
    }
    // footer
    g.fillStyle = T.rule; g.fillRect(M, H - 70, W - 2 * M, 2);
    g.fillStyle = T.soft; font(g, 18, 600); ls(g, 1.5); g.textAlign = 'left';
    g.fillText('WHY YOU KEEP SAVING THE GOOD STUFF FOR LATER  ·  POP STYLE, EDITORIAL PALETTE', M, H - 36);
    g.textAlign = 'right'; g.fillText(`DRAFT  ·  ${o.date || '06 DEC 2026'}  ·  ${no} / ${String(TOTAL).padStart(2, '0')}`, W - M, H - 36);
    ls(g, 0); g.restore();
    return { x: M, y: 284, w: W - 2 * M, h: H - 70 - 284 - 24 };
  }

  function panel(g, x, y, w, h, o) {
    o = o || {};
    g.save();
    g.fillStyle = o.fill || T.cream; g.fillRect(x, y, w, h);
    if (o.label) {
      g.fillStyle = o.labelColour || T.plum; font(g, 18, 700); ls(g, 1.8); g.textAlign = 'left'; g.textBaseline = 'alphabetic';
      g.fillText(o.label.toUpperCase(), x + 22, y + 36); ls(g, 0);
    }
    g.restore();
  }

  function tag(g, text, x, y, o) {
    o = o || {};
    g.save(); g.fillStyle = o.colour || T.plum; font(g, o.size || 18, o.weight || 700); ls(g, (o.size || 18) * 0.1);
    g.textAlign = o.align || 'left'; g.textBaseline = 'alphabetic'; g.fillText(String(text).toUpperCase(), x, y); ls(g, 0); g.restore();
  }

  function wrapLines(g, text, w) {
    const out = [];
    String(text).split('\n').forEach(par => {
      const words = par.split(/\s+/).filter(Boolean); let line = '';
      words.forEach(wd => { const t = line ? line + ' ' + wd : wd; if (g.measureText(t).width > w && line) { out.push(line); line = wd; } else line = t; });
      out.push(line);
    });
    return out;
  }

  function text(g, s, x, y, w, o) {
    o = o || {};
    const size = o.size || 22, lh = o.lh || Math.round(size * 1.4);
    g.save(); g.fillStyle = o.colour || T.ink; font(g, size, o.weight || 400); g.textAlign = 'left'; g.textBaseline = 'alphabetic';
    const lines = wrapLines(g, s, w); lines.forEach((l, i) => g.fillText(l, x, y + i * lh));
    g.restore(); return y + lines.length * lh;
  }

  function notes(g, x, y, w, items, o) {
    o = o || {};
    const size = o.size || 21, lh = Math.round(size * 1.38);
    if (o.head) { tag(g, o.head, x, y, { colour: o.headColour || T.forest, size: 19 }); y += Math.round(size * 1.6); }
    items.forEach(it => {
      g.save(); g.fillStyle = o.bullet || T.ochre; g.beginPath(); g.arc(x + 6, y - size * 0.32, 4.5, 0, Math.PI * 2); g.fill(); g.restore();
      y = text(g, it, x + 24, y, w - 24, { size, lh, colour: o.colour || T.ink }) + Math.round(size * 0.45);
    });
    return y;
  }

  function swatch(g, x, y, hex, name, role, o) {
    o = o || {};
    const w = o.w || 200, h = o.h || 120;
    g.save(); g.fillStyle = hex; g.fillRect(x, y, w, h);
    g.fillStyle = T.ink; font(g, 20, 700); g.textAlign = 'left'; g.textBaseline = 'alphabetic'; g.fillText(name, x, y + h + 30);
    g.fillStyle = T.soft; font(g, 17, 500); g.fillText(hex.toUpperCase(), x, y + h + 54);
    if (role) text(g, role, x, y + h + 80, w, { size: 17, colour: T.ink });
    g.restore();
  }

  function arrow(g, x1, y1, x2, y2, o) {
    o = o || {};
    g.save(); g.strokeStyle = o.colour || T.plum; g.lineWidth = o.lw || 2; g.lineCap = 'round';
    g.beginPath(); g.moveTo(x1, y1); g.lineTo(x2, y2); g.stroke();
    g.fillStyle = o.colour || T.plum; g.beginPath(); g.arc(x2, y2, 5, 0, Math.PI * 2); g.fill(); g.restore();
  }

  function done() { root.FRAME_READY = true; }

  root.SHEET = { W, H, M, T, SANS, ready, frame, panel, tag, text, notes, swatch, arrow, done, wrapLines };
})(typeof window !== 'undefined' ? window : globalThis);
